
{++++++++++++++++++++++++++++++++++++++RAPTOR++++++++++++++++++++++++++++++++++++++}
{+                                                                                +}
{+  Module : Reconfigurer                                                         +}
{+  Part of: SimulationEngine                                                     +}
{+  Purpose: Node and block reconfiguration algorithms                            +}
{+                                                                                +}
{+  Description: This module extracts and organizes reconfiguration algorithms    +}
{+               from ReconfigureNode.mod and ReconfigureBlock.mod into a         +}
{+               unified interface. It handles:                                   +}
{+               - Link status aggregation and determination                      +}
{+               - Priority-based node status determination                       +}
{+               - K-out-of-N evaluation for redundancy                           +}
{+               - Cold standby logic and deferred processing                     +}
{+               - Block-to-node propagation                                      +}
{+               - Iterative convergence for cold standby nodes                   +}
{+                                                                                +}
{+  Global Collections Used:                                                      +}
{+    - ColdChangeGroup: Nodes deferred for batch cold standby updates            +}
{+    - BlockTrigger: Triggers for block state synchronization                    +}
{+                                                                                +}
{+  Global Flags Used:                                                            +}
{+    - coldStandby: Node operates in cold standby mode                           +}
{+    - higherCold: Parent node is in cold standby                                +}
{+    - coldsAffected: Cold standby processing needed                             +}
{+    - simInProgress: Simulation running flag                                    +}
{+    - skipBackflow: Skip backflow during cold processing                        +}
{+                                                                                +}
{+  Path Counter Arrays (per node, per incoming path):                            +}
{+    - pathFailValue: Count of upstream failures                                 +}
{+    - pathIdleValue: Count of upstream idles                                    +}
{+    - pathStandbyValue: Count of upstream standbys                              +}
{+    - pathPMValue: Count of upstream PMs                                        +}
{+                                                                                +}
{+  Link Status Priority (highest to lowest):                                     +}
{+    LinkDown > LinkPM > LinkIdle > LinkStandby > LinkUp                         +}
{+                                                                                +}
{+  Node Status Determination (based on GoodPathsRequired):                       +}
{+    - AllUp: runs >= GoodPathsRequired AND all paths are up/standby             +}
{+    - Degraded: runs >= GoodPathsRequired but some paths degraded               +}
{+    - NodeStandby: runs+standbys >= GoodPathsRequired                           +}
{+    - NodeIdle: runs+standbys+idles >= GoodPathsRequired                        +}
{+    - NodePM: runs+standbys+idles+pms >= GoodPathsRequired                      +}
{+    - Down: insufficient paths available                                        +}
{+                                                                                +}
{++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++}


{=================================================================================}
{                         LINK STATUS MANAGEMENT                                  }
{=================================================================================}

{ UpdatePathCounters - Updates the path counter arrays for a specific path
  
  This procedure updates the pathFailValue, pathIdleValue, pathStandbyValue,
  and pathPMValue arrays for a specific incoming path based on the state
  change deltas.
  
  Parameters:
    IN node         - The node whose counters to update
    IN arrayIndex   - Index into the path arrays
    IN FailChange   - Delta for failure count
    IN IdleChange   - Delta for idle count
    IN StandbyChange - Delta for standby count
    IN pmChange     - Delta for PM count
    OUT fails, idles, standbys, pms - Updated counter values
}
PROCEDURE UpdatePathCounters(IN node : RBDNodeObj;
                             IN arrayIndex : INTEGER;
                             IN FailChange, IdleChange, StandbyChange, pmChange : INTEGER;
                             OUT fails, idles, standbys, pms : INTEGER);
BEGIN
   node.pathFailValue[arrayIndex] := node.pathFailValue[arrayIndex] + FailChange;
   fails := node.pathFailValue[arrayIndex];
   node.pathIdleValue[arrayIndex] := node.pathIdleValue[arrayIndex] + IdleChange;
   idles := node.pathIdleValue[arrayIndex];
   node.pathStandbyValue[arrayIndex] := node.pathStandbyValue[arrayIndex] + StandbyChange;
   standbys := node.pathStandbyValue[arrayIndex];  
   node.pathPMValue[arrayIndex] := node.pathPMValue[arrayIndex] + pmChange;
   pms := node.pathPMValue[arrayIndex];
END PROCEDURE;   {UpdatePathCounters}


{ DetermineLinkStatus - Determines the new link status from path counters
  
  This procedure determines the appropriate link status based on the
  current path counter values. The priority order is:
  LinkDown > LinkPM > LinkIdle > LinkStandby > LinkUp
  
  Parameters:
    IN fails, idles, standbys, pms - Current counter values
  
  Returns:
    The determined LinkStatusType
}
PROCEDURE DetermineLinkStatus(IN fails, idles, standbys, pms : INTEGER) : LinkStatusType;
BEGIN
   IF fails > 0          
      RETURN LinkDown; 
   ELSIF pms > 0
      RETURN LinkPM;
   ELSIF idles > 0 
      RETURN LinkIdle;
   ELSIF standbys > 0
      RETURN LinkStandby;         
   ELSE
      RETURN LinkUp;
   END IF;
END PROCEDURE;   {DetermineLinkStatus}


{ FindPathArrayIndex - Finds the array index for a given path
  
  This procedure searches the inPathsArray to find the index
  corresponding to a specific path ID.
  
  Parameters:
    IN node   - The node to search
    IN inPath - The path ID to find
  
  Returns:
    The array index, or 0 if not found (with error message)
}
PROCEDURE FindPathArrayIndex(IN node : RBDNodeObj; IN inPath : INTEGER) : INTEGER;
VAR
   i, arrayIndex : INTEGER;
BEGIN
   arrayIndex := 0;
   FOR i := 1 TO node.EconnectIntoNum
      IF inPath = node.inPathsArray[i]
         arrayIndex := i;
      END IF;
   END FOR;
   
   IF arrayIndex = 0
      NEW(message, 1..1);
      message[1] := "Error in ReconfigureNode!     "; 
      result := SendAlert(message, FALSE, FALSE, TRUE);
      DISPOSE(message);         
   END IF;
   
   RETURN arrayIndex;
END PROCEDURE;   {FindPathArrayIndex}


{ HandleLinkStatusChange - Handles a link status change
  
  This procedure handles the side effects of a link status change,
  including interrupting in-progress switches and handling cold
  standby block transitions.
  
  Parameters:
    IN link          - The link whose status changed
    IN oldLinkStatus - Previous link status
    IN newLinkStatus - New link status
}
PROCEDURE HandleLinkStatusChange(IN link : LinkObj;
                                 IN oldLinkStatus, newLinkStatus : LinkStatusType);
VAR
   block : RBDBlockObj;
BEGIN
   ASK link TO ChangeLinkStatus(newLinkStatus);
   
   {Interrupt in-progress switches}
   IF ((link.switchStatus = "autoInProgress") OR (link.switchStatus = "manualInProgress"))
      Interrupt(link, "PerformSwitch");
   END IF;
   
   {Handle cold standby block transitions}
   IF (coldStandby AND (oldLinkStatus = LinkUp) AND (newLinkStatus <> LinkUp))
      IF link.EconnectFRef = "RBDBlock"
         block := ASK root Child("RBDBlock", link.EconnectFromId);
         IF block.opStatus = Running
            ASK block TO ChangeBlockState(Standby, block.activeStatus, "");
            IF block.hasDepObjects
               ASK block TO BackFlowDependencies(NodeStandby);
            END IF;
            IF SimTime > 0.0
               ASK block TO SetInterruptReason("Switched_Off");
               IF block.FailWait
                  Interrupt(block, "Run");
               ELSIF block.ZeroWait
                  ASK BlockTrigger[block.seqNum] TO Release;
               END IF;
            END IF;     
         END IF;
      END IF;
   END IF;
END PROCEDURE;   {HandleLinkStatusChange}


{=================================================================================}
{                    NODE STATUS AGGREGATION                                      }
{=================================================================================}

{ AggregateLinkStatuses - Aggregates all incoming link statuses for a node
  
  This procedure examines all incoming links to a node and counts
  how many are in each status category. It also builds a string
  describing the link states for event logging.
  
  Parameters:
    IN  node     - The node to aggregate
    OUT runs, fails, idles, standbys, pms - Counts of links in each status
    OUT linkString - Description string for event logging
}
PROCEDURE AggregateLinkStatuses(IN node : RBDNodeObj;
                                OUT runs, fails, idles, standbys, pms : INTEGER;
                                OUT linkString : STRING);
VAR
   i, path : INTEGER;
   link    : LinkObj;
BEGIN
   runs := 0;
   fails := 0;
   idles := 0;
   standbys := 0;
   pms := 0;
   ASK node TO SetNumGoodPaths(0);
   linkString := "";
   
   FOR i := 1 TO node.EconnectIntoNum
      path := node.inPathsArray[i];
      link := ASK root Child("RBDLink", path);                         
      CASE link.Status            
         WHEN LinkUp:
            IF ((link.switchStatus = "manualInProgress") OR (link.switchStatus = "autoInProgress"))
               INC(fails);
               linkString := linkString + "_dsw" + INTTOSTR(path);                 
            ELSE
               INC(runs);
               linkString := linkString + "_ur" + INTTOSTR(path);
            END IF;                                             
         WHEN LinkDown:
            INC(fails);
            linkString := linkString + "_df" + INTTOSTR(path);
         WHEN LinkIdle:
            INC(idles);
            linkString := linkString + "_di" + INTTOSTR(path);
         WHEN LinkStandby: 
            IF ((link.switchStatus = "manualInProgress") OR (link.switchStatus = "autoInProgress"))
               INC(fails);
               linkString := linkString + "_dsw" + INTTOSTR(path);                 
            ELSE
               INC(standbys);                    
               linkString := linkString + "_us" + INTTOSTR(path);
            END IF;
         WHEN LinkPM: 
            INC(pms);
            linkString := linkString + "_dp" + INTTOSTR(path);
         WHEN LinkDone:
            INC(fails);
            linkString := linkString + "_dd" + INTTOSTR(path);
         OTHERWISE 
            NEW(message, 1..1);
            message[1] := "Error in link status logic!     "; 
            result := SendAlert(message, FALSE, FALSE, TRUE);
            DISPOSE(message); 
      END CASE;
   END FOR;
   
   ASK node TO SetNumGoodPaths(runs);
END PROCEDURE;   {AggregateLinkStatuses}


{ DetermineNodeStatus - Determines the new node status from aggregated link counts
  
  This procedure determines the appropriate node status based on the
  aggregated link status counts and the GoodPathsRequired threshold.
  
  The logic implements K-out-of-N redundancy:
  - If runs >= GoodPathsRequired: AllUp or Degraded
  - If runs+standbys >= GoodPathsRequired: NodeStandby
  - If runs+standbys+idles >= GoodPathsRequired: NodeIdle
  - If runs+standbys+idles+pms >= GoodPathsRequired: NodePM
  - Otherwise: Down
  
  Parameters:
    IN  node     - The node to evaluate
    IN  runs, fails, idles, standbys, pms - Counts of links in each status
    OUT newNodeStatus - The determined node status
    OUT statusString  - Description string for event logging
}
PROCEDURE DetermineNodeStatus(IN node : RBDNodeObj;
                              IN runs, fails, idles, standbys, pms : INTEGER;
                              OUT newNodeStatus : NodeStatusType;
                              OUT statusString : STRING);
BEGIN
   IF node.GoodPathsRequired > node.EconnectIntoNum     {node is cut}
      newNodeStatus := Down;
      statusString := "Bad";
   ELSIF runs = node.EconnectIntoNum
      newNodeStatus := AllUp;
      statusString := "Good";
   ELSIF runs >= node.GoodPathsRequired
      IF (runs + standbys) = node.EconnectIntoNum    {to fix error 999}
         newNodeStatus := AllUp;
         statusString := "Good";
      ELSE
         newNodeStatus := Degraded;
         statusString := "Degraded";
      END IF;
   ELSIF runs + standbys >= node.GoodPathsRequired
      newNodeStatus := NodeStandby;
      statusString := "Standby";
   ELSIF idles + runs + standbys >= node.GoodPathsRequired
      newNodeStatus := NodeIdle;
      statusString := "Idle";
   ELSIF pms + idles + runs + standbys >= node.GoodPathsRequired
      newNodeStatus := NodePM;
      statusString := "NodePM";
   ELSIF fails > 0
      newNodeStatus := Down;
      statusString := "Bad";
   ELSE
      NEW(message, 1..1);
      message[1] := "Error in node status logic!     "; 
      result := SendAlert(message, FALSE, FALSE, TRUE);
      DISPOSE(message); 
   END IF;
END PROCEDURE;   {DetermineNodeStatus}


{ WriteNodeReconfigEvent - Writes a node reconfiguration event to the log
  
  This procedure writes an event log entry for a node reconfiguration,
  including the status and link details.
  
  Parameters:
    IN node         - The node being reconfigured
    IN statusString - Status description
    IN linkString   - Link details description
}
PROCEDURE WriteNodeReconfigEvent(IN node : RBDNodeObj;
                                 IN statusString, linkString : STRING);
VAR
   hier : RBDHierObj;
BEGIN
   IF EventsFile
      IF (node.typeNode = 5)
         hier := ASK root Child("RBDHier", node.parentID);
         WriteEvents(SimTime, "Hier", hier.name, statusString, 
                     INTTOSTR(node.NumGoodPaths) + "-" + INTTOSTR(node.GoodPathsRequired) +
                     "/" + INTTOSTR(node.EconnectIntoNum) + linkString);
      ELSE
         WriteEvents(SimTime, "Node", node.name, statusString, 
                     INTTOSTR(node.NumGoodPaths) + "-" + INTTOSTR(node.GoodPathsRequired) + 
                     "/" + INTTOSTR(node.EconnectIntoNum) + linkString);
      END IF;    
   END IF;
END PROCEDURE;   {WriteNodeReconfigEvent}


{=================================================================================}
{                    COLD STANDBY HANDLING                                        }
{=================================================================================}

{ AddToColdChangeGroup - Adds a node to the cold change group
  
  This procedure adds a node to the ColdChangeGroup for deferred
  processing during cold standby operations.
  
  Parameters:
    IN node - The node to add
}
PROCEDURE AddToColdChangeGroup(IN node : RBDNodeObj);
BEGIN
   coldsAffected := TRUE;
   IF NOT (ColdChangeGroup.Includes(node))
      ASK ColdChangeGroup TO Add(node);
   END IF;
END PROCEDURE;   {AddToColdChangeGroup}


{ ShouldProcessImmediately - Determines if node should be processed immediately
  
  This procedure determines whether a node's reconfiguration should be
  processed immediately or deferred to the ColdChangeGroup.
  
  Immediate processing occurs when:
  - Not in cold standby mode, OR
  - higherCold flag is set (parent is in cold standby)
  
  Parameters:
    IN linkStatusChanged - Whether a link status changed
    IN inPath            - The incoming path (0 if called due to phasing)
    IN coldStandby       - Whether node is in cold standby mode
    IN higherCold        - Whether parent is in cold standby
  
  Returns:
    TRUE if should process immediately, FALSE if should defer
}
PROCEDURE ShouldProcessImmediately(IN linkStatusChanged : BOOLEAN;
                                   IN inPath : INTEGER;
                                   IN coldStandby, higherCold : BOOLEAN) : BOOLEAN;
BEGIN
   IF ((linkStatusChanged) OR (inPath = 0))
      IF ((NOT coldStandby) OR (higherCold))
         RETURN TRUE;
      ELSE
         RETURN FALSE;
      END IF;
   ELSE
      RETURN FALSE;
   END IF;
END PROCEDURE;   {ShouldProcessImmediately}


{=================================================================================}
{                    MAIN RECONFIGURE NODE PROCEDURE                              }
{=================================================================================}

{ ExecuteReconfigureNode - Main entry point for node reconfiguration
  
  This procedure is the main entry point for the ReconfigureNode algorithm.
  It handles:
  1. Updating path counters for the specified path
  2. Determining new link status
  3. Handling link status changes
  4. Aggregating all link statuses
  5. Determining new node status
  6. Triggering ChangeNodeState if status changed
  7. Handling cold standby deferral
  
  Parameters:
    IN node          - The node to reconfigure
    IN RunChange     - Delta for running count
    IN FailChange    - Delta for failure count
    IN IdleChange    - Delta for idle count
    IN StandbyChange - Delta for standby count
    IN pmChange      - Delta for PM count
    IN inPath        - The incoming path ID (0 if called due to phasing)
}
PROCEDURE ExecuteReconfigureNode(IN node : RBDNodeObj;
                                 IN RunChange, FailChange, IdleChange,
                                    StandbyChange, pmChange, inPath : INTEGER);
VAR
   arrayIndex, fails, idles, standbys, pms,
   runs, aggFails, aggIdles, aggStandbys, aggPms : INTEGER;
   link                                          : LinkObj;
   oldLinkStatus, newLinkStatus                  : LinkStatusType;
   newNodeStatus                                 : NodeStatusType;
   linkStatusChanged                             : BOOLEAN;
   statusString, linkString                      : STRING;
BEGIN
   linkStatusChanged := FALSE;
   newNodeStatus := node.Status;
   
   {Step 1: Update path counters and determine link status for specified path}
   IF inPath <> 0    {0 if called due to phasing}       
      arrayIndex := FindPathArrayIndex(node, inPath);
      IF arrayIndex = 0
         RETURN;  {Error already reported}
      END IF;
      
      UpdatePathCounters(node, arrayIndex, FailChange, IdleChange, StandbyChange, pmChange,
                         fails, idles, standbys, pms);
      
      newLinkStatus := DetermineLinkStatus(fails, idles, standbys, pms);
      
      {Step 2: Change link status if necessary}
      link := ASK root Child("RBDLink", inPath);    
      oldLinkStatus := link.Status;
      IF oldLinkStatus <> newLinkStatus
         HandleLinkStatusChange(link, oldLinkStatus, newLinkStatus);
         linkStatusChanged := TRUE;
      END IF;
   END IF;
   
   {Step 3: Determine if we should process immediately or defer}
   IF ShouldProcessImmediately(linkStatusChanged, inPath, node.coldStandby, node.higherCold)
      {Step 4: Aggregate all link statuses}
      AggregateLinkStatuses(node, runs, aggFails, aggIdles, aggStandbys, aggPms, linkString);
      
      {Step 5: Determine new node status}
      DetermineNodeStatus(node, runs, aggFails, aggIdles, aggStandbys, aggPms,
                          newNodeStatus, statusString);
      
      {Step 6: Write event log}
      WriteNodeReconfigEvent(node, statusString, linkString);
      
      {Step 7: Trigger ChangeNodeState if status changed}
      IF node.Status <> newNodeStatus
         ASK node TO ChangeNodeState(newNodeStatus, node.activeStatus);
      END IF;
   ELSIF ((linkStatusChanged) OR (inPath = 0)) AND (node.coldStandby)
      {Step 8: Defer to cold change group}
      AddToColdChangeGroup(node);
   END IF;
END PROCEDURE;   {ExecuteReconfigureNode}


{=================================================================================}
{                    BLOCK RECONFIGURATION                                        }
{=================================================================================}

{ DetermineBlockBackFlowType - Determines the backflow type for a block state change
  
  This procedure determines what type of backflow should be triggered
  based on the block's state change deltas.
  
  Parameters:
    IN  RunChange, FailChange, IdleChange, StandbyChange, pmChange - State deltas
    OUT changeType - The determined change type for backflow
    OUT shouldBackFlow - Whether backflow should be triggered
}
PROCEDURE DetermineBlockBackFlowType(IN RunChange, FailChange, IdleChange,
                                     StandbyChange, pmChange : INTEGER;
                                     OUT changeType : NodeStatusType;
                                     OUT shouldBackFlow : BOOLEAN);
BEGIN
   shouldBackFlow := FALSE;
   changeType := AllUp;  {default}
   
   IF ((FailChange = 1) OR (pmChange = 1))  {block just failed or was cut}
      changeType := Down;
      shouldBackFlow := TRUE;
   ELSIF (StandbyChange = 1)
      changeType := NodeStandby;
      shouldBackFlow := TRUE;
   ELSIF ((RunChange = 1) AND ((FailChange = -1) OR (StandbyChange = -1) OR (pmChange = -1)))
      changeType := AllUp;
      shouldBackFlow := TRUE;
   ELSIF ((IdleChange = 1) AND ((FailChange = -1) OR (StandbyChange = -1) OR (pmChange = 1)))
      changeType := AllUp;
      shouldBackFlow := TRUE;
   END IF;
END PROCEDURE;   {DetermineBlockBackFlowType}


{ ExecuteReconfigureBlock - Main entry point for block reconfiguration
  
  This procedure is the main entry point for the ReconfigureBlock algorithm.
  It handles:
  1. Triggering BackFlowDependencies if the block has dependencies
  2. Propagating the state change to the block's EFPA node
  
  Parameters:
    IN block         - The block to reconfigure
    IN RunChange     - Delta for running count
    IN FailChange    - Delta for failure count
    IN IdleChange    - Delta for idle count
    IN StandbyChange - Delta for standby count
    IN pmChange      - Delta for PM count
}
PROCEDURE ExecuteReconfigureBlock(IN block : RBDBlockObj;
                                  IN RunChange, FailChange, IdleChange,
                                     StandbyChange, pmChange : INTEGER);
VAR
   tempNode       : RBDNodeObj;
   changeType     : NodeStatusType;
   shouldBackFlow : BOOLEAN;
BEGIN
   {Step 1: Handle dependency backflow}
   IF ((block.hasDepObjects) AND (simInProgress))
      DetermineBlockBackFlowType(RunChange, FailChange, IdleChange, StandbyChange, pmChange,
                                 changeType, shouldBackFlow);
      IF shouldBackFlow
         ASK block TO BackFlowDependencies(changeType);
      END IF;
   END IF;
   
   {Step 2: Propagate to EFPA node}
   tempNode := ASK window Descendant("RBDNode", block.EFPAnode);                       
   ASK tempNode TO ReconfigureNode(RunChange, FailChange, IdleChange, StandbyChange, pmChange, block.EFPAlink);
END PROCEDURE;   {ExecuteReconfigureBlock}


{=================================================================================}
{                    COLD STANDBY ITERATIVE CONVERGENCE                           }
{=================================================================================}

{ ProcessColdChangeGroup - Processes all nodes in the cold change group
  
  This procedure iterates through all nodes in the ColdChangeGroup
  and runs their cold logic. It continues until no more changes occur.
}
PROCEDURE ProcessColdChangeGroup;
VAR
   node : RBDNodeObj;
BEGIN
   FOREACH node IN ColdChangeGroup
      ASK node TO RunColdLogic;
      ASK ColdChangeGroup TO RemoveThis(node);
   END FOREACH;
END PROCEDURE;   {ProcessColdChangeGroup}


{ ExecuteCheckColds - Main entry point for cold standby convergence
  
  This procedure implements the iterative convergence algorithm for
  cold standby processing. It:
  1. Processes all nodes in ColdChangeGroup
  2. Calls ResendBackFlow to re-evaluate dependencies
  3. Repeats until no more changes occur
  
  This ensures that all cold standby transitions are properly
  synchronized across the system.
}
PROCEDURE ExecuteCheckColds;
VAR
   someColdsChanged, completed : BOOLEAN;
BEGIN
   completed := FALSE;
   skipBackflow := FALSE;   
   
   WHILE NOT completed
      someColdsChanged := FALSE;
      WHILE coldsAffected
         someColdsChanged := TRUE;
         coldsAffected := FALSE;
         ProcessColdChangeGroup;
      END WHILE;
      
      completed := TRUE;
      IF someColdsChanged
         skipBackflow := TRUE;  {Ensure blocks connected to standby node stay idle after ResendBackFlow}
         ResendBackFlow;         
      END IF;
      
      IF coldsAffected
         completed := FALSE;
      END IF;            
   END WHILE;
   
   skipBackflow := FALSE;
END PROCEDURE;   {ExecuteCheckColds}


{=================================================================================}
{                    SYSTEM RECONFIGURATION                                       }
{=================================================================================}

{ ExecuteReconfigureSystem - Reconfigures the system after a path change
  
  This procedure handles system-level reconfiguration when a path
  becomes unavailable. It decrements the active path count and
  propagates the change to the EFPA node.
  
  Parameters:
    IN block  - The block whose path changed
    IN inPath - The path ID
}
PROCEDURE ExecuteReconfigureSystem(IN block : RBDBlockObj; IN inPath : INTEGER);
VAR
   tempNode : RBDNodeObj;
BEGIN
   ASK block TO SetNumActivePaths(block.NumActivePaths - 1);
   tempNode := ASK window Descendant("RBDNode", block.EFPAnode);              
   ASK tempNode TO ReconfigureSystem(block.EFPAlink);
END PROCEDURE;   {ExecuteReconfigureSystem}


{=================================================================================}
{                    UTILITY PROCEDURES                                           }
{=================================================================================}

{ ValidateReconfigurationDeltas - Validates that reconfiguration deltas are valid
  
  This procedure checks that the computed state change deltas are valid
  for reconfiguration. The sum of absolute values should equal 2
  (one increment and one decrement) or 0 (no change).
  
  Parameters:
    IN runChange, failChange, idleChange, standbyChange, pmChange - Delta values
  
  Returns:
    TRUE if deltas are valid, FALSE otherwise
}
PROCEDURE ValidateReconfigurationDeltas(IN runChange, failChange, idleChange,
                                        standbyChange, pmChange : INTEGER) : BOOLEAN;
VAR
   sumAbs : INTEGER;
BEGIN
   sumAbs := ABS(runChange) + ABS(failChange) + ABS(idleChange) + ABS(standbyChange) + ABS(pmChange);
   IF ((sumAbs = 2) OR (sumAbs = 0))
      RETURN TRUE;
   ELSE
      NEW(message, 1..1);
      message[1] := "Error in reconfiguration calculation!     "; 
      result := SendAlert(message, FALSE, FALSE, TRUE);
      DISPOSE(message);
      RETURN FALSE;
   END IF;
END PROCEDURE;   {ValidateReconfigurationDeltas}


{ GetDownNum - Gets the count of down paths for a specific incoming path
  
  This procedure returns the sum of failure and PM counts for a
  specific incoming path, used for determining path availability.
  
  Parameters:
    IN  node    - The node to query
    IN  inPath  - The path ID
    OUT downNum - The count of down paths
}
PROCEDURE GetDownNum(IN node : RBDNodeObj; IN inPath : INTEGER; OUT downNum : INTEGER);
VAR
   arrayIndex, i : INTEGER;
BEGIN
   arrayIndex := 0;
   FOR i := 1 TO node.EconnectIntoNum
      IF inPath = node.inPathsArray[i]
         arrayIndex := i;
      END IF;
   END FOR;
   
   IF arrayIndex = 0
      NEW(message, 1..1);
      message[1] := "Error in GetDownNum!     "; 
      result := SendAlert(message, FALSE, FALSE, TRUE);
      DISPOSE(message);
      downNum := 0;
      RETURN;
   END IF;
   
   downNum := node.pathFailValue[arrayIndex] + node.pathPMValue[arrayIndex];
END PROCEDURE;   {GetDownNum}
