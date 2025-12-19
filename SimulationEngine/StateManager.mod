
{++++++++++++++++++++++++++++++++++++++RAPTOR++++++++++++++++++++++++++++++++++++++}
{+                                                                                +}
{+  Module : StateManager                                                         +}
{+  Part of: SimulationEngine                                                     +}
{+  Purpose: Consolidated state management for nodes and blocks                   +}
{+                                                                                +}
{+  Description: This module extracts and organizes state management algorithms   +}
{+               from ChangeNodeState.mod and ChangeBlockState.mod into a         +}
{+               unified interface. It handles:                                   +}
{+               - Node state transitions (6 states: AllUp, Degraded, Down,       +}
{+                 NodeIdle, NodeStandby, NodePM)                                 +}
{+               - Block state transitions (8 states: Running, Repairing,         +}
{+                 RepHold, PM, PMhold, Idle, Standby, Done)                      +}
{+               - Graphics updates and visual representation                     +}
{+               - Statistics and cost tracking                                   +}
{+               - State change matrix calculations                               +}
{+               - Hierarchy integration                                          +}
{+                                                                                +}
{+  Global Collections Used:                                                      +}
{+    - ColdChangeGroup: Nodes deferred for batch cold standby updates            +}
{+    - NodeFailureGroup: Nodes that failed during phase changes                  +}
{+    - BlockTrigger: Triggers for block state synchronization                    +}
{+                                                                                +}
{+  Global Flags Used:                                                            +}
{+    - SystemStateChange: Set TRUE on any state change                           +}
{+    - SystemUp: Indicates End node operational status                           +}
{+    - coldsAffected: Indicates cold standby processing needed                   +}
{+    - runCompleted: Simulation completion flag                                  +}
{+    - GraphicsOutput: Enable/disable graphics updates                           +}
{+    - weakAnalysis: Enable time-in-state tracking                               +}
{+    - costAnalysis: Enable cost accumulation tracking                           +}
{+                                                                                +}
{++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++}


{=================================================================================}
{                         NODE STATE MANAGEMENT SECTION                           }
{=================================================================================}

{ ComputeNodeStateChanges - Calculates the state change deltas for node transitions
  
  This procedure implements the complex state change matrix that determines
  runChange, failChange, idleChange, standbyChange, and pmChange values
  based on prior and new node states and active status transitions.
  
  The matrix handles 162 possible state transition combinations across:
  - 6 node states (AllUp, Degraded, Down, NodeIdle, NodeStandby, NodePM)
  - 3 active statuses (Linked, Cut, Active)
  
  Parameters:
    IN  priorStatus     - Previous node operational status
    IN  newStatus       - New node operational status  
    IN  oldActiveStatus - Previous active status (Linked/Cut/Active)
    IN  newActiveStatus - New active status (Linked/Cut/Active)
    OUT runChange       - Delta for running path count (-1, 0, or 1)
    OUT failChange      - Delta for failed path count (-1, 0, or 1)
    OUT idleChange      - Delta for idle path count (-1, 0, or 1)
    OUT standbyChange   - Delta for standby path count (-1, 0, or 1)
    OUT pmChange        - Delta for PM path count (-1, 0, or 1)
}
PROCEDURE ComputeNodeStateChanges(IN  priorStatus, newStatus    : NodeStatusType;
                                  IN  oldActiveStatus, 
                                      newActiveStatus           : ActiveStatusType;
                                  OUT runChange, failChange, 
                                      idleChange, standbyChange,
                                      pmChange                  : INTEGER);
BEGIN
   runChange:=0;
   failChange:=0;
   idleChange:=0;
   standbyChange:=0;
   pmChange:=0;
   
   IF ((oldActiveStatus=Linked) AND (newActiveStatus=Linked))
      {do nothing - no active status change}
   ELSIF ((oldActiveStatus=Cut) AND (newActiveStatus=Cut))
      {do nothing - no active status change}        
   ELSIF ((oldActiveStatus=Cut) AND (newActiveStatus=Linked))
      runChange:=1;
      failChange:=-1;
   ELSIF ((oldActiveStatus=Linked) AND (newActiveStatus=Cut))
      runChange:=-1;
      failChange:=1;
   ELSIF (oldActiveStatus=Linked)     {now Active}           
      IF ((newStatus=AllUp) OR (newStatus=Degraded))       
         {do nothing}
      ELSIF (newStatus=NodeStandby) 
         runChange:=-1;
         standbyChange:=1;
      ELSIF (newStatus=NodeIdle) 
         runChange:=-1;
         idleChange:=1;
      ELSIF (newStatus=NodePM) 
         runChange:=-1;
         pmChange:=1;
      ELSIF (newStatus=Down) 
         runChange:=-1;
         failChange:=1;
      END IF;
   ELSIF (oldActiveStatus=Cut)     {now Active}
      IF ((newStatus=AllUp) OR (newStatus=Degraded))       
         failChange:=-1;
         runChange:=1;
      ELSIF (newStatus=NodeStandby) 
         failChange:=-1;
         standbyChange:=1;
      ELSIF (newStatus=NodeIdle) 
         failChange:=-1;
         idleChange:=1;
      ELSIF (newStatus=NodePM) 
         failChange:=-1;
         pmChange:=1;
      ELSIF (newStatus=Down) 
         {do nothing}
      END IF;
   ELSIF ((priorStatus=AllUp) OR (priorStatus=Degraded))     {were Active}
      IF (newActiveStatus=Linked)      
         {do nothing}
      ELSIF (newActiveStatus=Cut)       
         runChange:=-1;
         failChange:=1;
      ELSIF ((newStatus=AllUp) OR (newStatus=Degraded))       
         {do nothing}
      ELSIF (newStatus=NodeStandby) 
         runChange:=-1;
         standbyChange:=1;
      ELSIF (newStatus=NodeIdle) 
         runChange:=-1;
         idleChange:=1;
      ELSIF (newStatus=NodePM) 
         runChange:=-1;
         pmChange:=1;
      ELSIF (newStatus=Down) 
         runChange:=-1;
         failChange:=1;
      END IF;
   ELSIF (priorStatus=NodeStandby)     
      IF (newActiveStatus=Linked)      
         standbyChange:=-1;
         runChange:=1;
      ELSIF (newActiveStatus=Cut)       
         standbyChange:=-1;
         failChange:=1;
      ELSIF ((newStatus=AllUp) OR (newStatus=Degraded))       
         standbyChange:=-1;
         runChange:=1;
      ELSIF (newStatus=NodeStandby) 
         {do nothing};
      ELSIF (newStatus=NodeIdle) 
         standbyChange:=-1;
         idleChange:=1;
      ELSIF (newStatus=NodePM) 
         standbyChange:=-1;
         pmChange:=1;
      ELSIF (newStatus=Down) 
         standbyChange:=-1;
         failChange:=1;
      END IF;
   ELSIF (priorStatus=NodeIdle)     
      IF (newActiveStatus=Linked)      
         idleChange:=-1;
         runChange:=1;
      ELSIF (newActiveStatus=Cut)       
         idleChange:=-1;
         failChange:=1;
      ELSIF ((newStatus=AllUp) OR (newStatus=Degraded))       
         idleChange:=-1;
         runChange:=1;
      ELSIF (newStatus=NodeStandby) 
         idleChange:=-1;
         standbyChange:=1;
      ELSIF (newStatus=NodeIdle) 
         {do nothing}
      ELSIF (newStatus=NodePM) 
         idleChange:=-1;
         pmChange:=1;
      ELSIF (newStatus=Down) 
         idleChange:=-1;
         failChange:=1;
      END IF;
   ELSIF (priorStatus=NodePM)     
      IF (newActiveStatus=Linked)      
         pmChange:=-1;
         runChange:=1;
      ELSIF (newActiveStatus=Cut)       
         pmChange:=-1;
         failChange:=1;
      ELSIF ((newStatus=AllUp) OR (newStatus=Degraded))       
         pmChange:=-1;
         runChange:=1;
      ELSIF (newStatus=NodeStandby) 
         pmChange:=-1;
         standbyChange:=1;
      ELSIF (newStatus=NodeIdle) 
         pmChange:=-1;
         idleChange:=1;
      ELSIF (newStatus=NodePM) 
         {do nothing}
      ELSIF (newStatus=Down) 
         pmChange:=-1;
         failChange:=1;
      END IF;
   ELSIF (priorStatus=Down)     
      IF (newActiveStatus=Linked)      
         failChange:=-1;
         runChange:=1;
      ELSIF (newActiveStatus=Cut)       
         {do nothing}
      ELSIF ((newStatus=AllUp) OR (newStatus=Degraded))       
         failChange:=-1;
         runChange:=1;
      ELSIF (newStatus=NodeStandby) 
         failChange:=-1;
         standbyChange:=1;
      ELSIF (newStatus=NodeIdle) 
         failChange:=-1;
         idleChange:=1;
      ELSIF (newStatus=NodePM) 
         failChange:=-1;
         pmChange:=1;
      ELSIF (newStatus=Down) 
         {do nothing}
      END IF;
   END IF;
END PROCEDURE;   {ComputeNodeStateChanges}


{ UpdateNodeGraphics - Updates the visual representation of a node
  
  This procedure handles the graphics updates for node state changes,
  setting the appropriate color based on the node's current status
  and type.
  
  Color mapping:
    AllUp      -> LimeGreen (or DarkSlateBlue for IN nodes)
    Degraded   -> Yellow
    NodeIdle   -> Sienna
    NodeStandby-> Blue
    NodePM     -> Orange
    Down       -> Red
  
  Parameters:
    IN node      - The node object to update
    IN newStatus - The new status to display
}
PROCEDURE UpdateNodeGraphics(IN node : RBDNodeObj; IN newStatus : NodeStatusType);
VAR
   nodeImage : ImageObj;
BEGIN
   IF GraphicsOutput   
      nodeImage := ASK node Descendant("Node", 602); 
      IF ((node.typeNode<>1) AND (node.typeNode<>3))
         CASE newStatus
            WHEN AllUp:
               IF node.typeNode = 4
                  ASK nodeImage TO SetColor(DarkSlateBlue); 
               ELSIF node.typeNode = 5
                  ASK nodeImage TO SetColor(LimeGreen);  
               ELSE                       
                  ASK nodeImage TO SetColor(LimeGreen);
               END IF;
               ASK nodeImage TO SetTranslation(nodeImage.Translation.x, nodeImage.Translation.y);
            WHEN Degraded:
               ASK nodeImage TO SetColor(Yellow);
               ASK nodeImage TO SetTranslation(nodeImage.Translation.x, nodeImage.Translation.y);
            WHEN NodeIdle:
               ASK nodeImage TO SetColor(Sienna);
               ASK nodeImage TO SetTranslation(nodeImage.Translation.x, nodeImage.Translation.y);
            WHEN NodeStandby:
               ASK nodeImage TO SetColor(Blue);
               ASK nodeImage TO SetTranslation(nodeImage.Translation.x, nodeImage.Translation.y);
            WHEN NodePM:
               ASK nodeImage TO SetColor(Orange);
               ASK nodeImage TO SetTranslation(nodeImage.Translation.x, nodeImage.Translation.y);
            WHEN Down:
               ASK nodeImage TO SetColor(Red);
               ASK nodeImage TO SetTranslation(nodeImage.Translation.x, nodeImage.Translation.y);
            OTHERWISE 
               NEW(message,1..1);
               message[1]:="Unknown node status color!     "; 
               result:=SendAlert(message,FALSE, FALSE, TRUE);
               DISPOSE(message);   
         END CASE;
      END IF;
      ASK node TO Draw; 
   END IF;
END PROCEDURE;   {UpdateNodeGraphics}


{ UpdateNodeStatistics - Updates time-in-state statistics for weak link analysis
  
  This procedure accumulates time spent in each node state for weak link
  analysis. It calculates the duration since the last state change and
  adds it to the appropriate time accumulator.
  
  Time accumulators:
    NodeGreenTime  - Time in AllUp state
    NodeYellowTime - Time in Degraded state
    NodeRedTime    - Time in Down state
    NodeBlueTime   - Time in NodeStandby state
    NodeBrownTime  - Time in NodeIdle state
    NodeOrangeTime - Time in NodePM state
  
  Parameters:
    IN node        - The node object
    IN priorStatus - The status being exited
    IN statusTime  - Duration spent in the prior status
}
PROCEDURE UpdateNodeStatistics(IN node : RBDNodeObj; 
                               IN priorStatus : NodeStatusType;
                               IN statusTime : REAL);
VAR
   hier : RBDHierObj;
BEGIN
   IF (weakAnalysis AND (node.typeNode<>1))
      CASE priorStatus
         WHEN AllUp:
            NodeGreenTime[node.seqNum]:=NodeGreenTime[node.seqNum]+statusTime;
         WHEN Degraded:
            NodeYellowTime[node.seqNum]:=NodeYellowTime[node.seqNum]+statusTime;
         WHEN Down:
            NodeRedTime[node.seqNum]:=NodeRedTime[node.seqNum]+statusTime;
            IF node.typeNode=5
               hier := ASK root Child("RBDHier",node.parentID);
               INC(hierDE[hier.seqNum]);
            END IF;   
         WHEN NodeStandby:
            NodeBlueTime[node.seqNum]:=NodeBlueTime[node.seqNum]+statusTime;
         WHEN NodeIdle:
            NodeBrownTime[node.seqNum]:=NodeBrownTime[node.seqNum]+statusTime;
         WHEN NodePM:
            NodeOrangeTime[node.seqNum]:=NodeOrangeTime[node.seqNum]+statusTime;
            IF node.typeNode=5
               hier := ASK root Child("RBDHier",node.parentID);
               INC(hierDE[hier.seqNum]);
            END IF;   
         OTHERWISE
      END CASE; 
   END IF;
END PROCEDURE;   {UpdateNodeStatistics}


{ ComputeHierarchyDeltas - Computes hierarchy status change deltas
  
  This procedure calculates the delta values for hierarchy status
  tracking when a node's status changes. Used for OUT nodes (typeNode=5)
  to update their parent hierarchy's status counters.
  
  Parameters:
    IN  priorStatus - Previous node status
    IN  newStatus   - New node status
    OUT gre, yel, sie, blu, red, ora - Delta values for each status color
}
PROCEDURE ComputeHierarchyDeltas(IN  priorStatus, newStatus : NodeStatusType;
                                 OUT gre, yel, sie, blu, red, ora : INTEGER);
BEGIN
   gre:=0;
   yel:=0;
   sie:=0;
   blu:=0;
   red:=0;
   ora:=0;
   
   IF priorStatus<>newStatus
      CASE priorStatus
         WHEN AllUp:
            gre:=-1;
         WHEN Degraded:
            yel:=-1;
         WHEN NodeIdle:
            sie:=-1;
         WHEN NodeStandby:
            blu:=-1;
         WHEN Down:
            red:=-1;
         WHEN NodePM:
            ora:=-1;
         OTHERWISE 
            NEW(message,1..1);
            message[1]:="Unknown hierarchy status color!     "; 
            result:=SendAlert(message,FALSE, FALSE, TRUE);
            DISPOSE(message);   
      END CASE;
      CASE newStatus
         WHEN AllUp:
            gre:=1;
         WHEN Degraded:
            yel:=1;
         WHEN NodeIdle:
            sie:=1;
         WHEN NodeStandby:
            blu:=1;
         WHEN Down:
            red:=1;
         WHEN NodePM:
            ora:=1;
         OTHERWISE 
            NEW(message,1..1);
            message[1]:="Unknown hierarchy status color!     "; 
            result:=SendAlert(message,FALSE, FALSE, TRUE);
            DISPOSE(message);   
      END CASE;
   END IF;
END PROCEDURE;   {ComputeHierarchyDeltas}


{ HandleEndNodeTransition - Handles system-level transitions for End nodes
  
  This procedure manages the special logic for End nodes (typeNode=3)
  which represent the overall system status. It handles:
  - Setting SystemUp flag
  - Calling AnalyzeSystem
  - Managing termination counters
  - Recording system repair times
  
  Parameters:
    IN node        - The End node
    IN priorStatus - Previous status
    IN newStatus   - New status
}
PROCEDURE HandleEndNodeTransition(IN node : RBDNodeObj;
                                  IN priorStatus, newStatus : NodeStatusType);
BEGIN
   IF ( ((priorStatus=AllUp) OR (priorStatus=Degraded) OR (priorStatus=NodeStandby)) AND
        ((newStatus=Down) OR (newStatus=NodeIdle) OR (newStatus=NodePM)) ) 
      {was up, now down}
      SystemUp:=FALSE;
      AnalyzeSystem;
   ELSIF ( ((priorStatus=Down) OR (priorStatus=NodeIdle) OR (priorStatus=NodePM)) AND
           ((newStatus=AllUp) OR (newStatus=Degraded) OR (newStatus=NodeStandby)) )                                   
      {was down, now up}
      SystemUp:=TRUE;
      IF ((CountFailure) AND (termType=2))
         termCounter:=termCounter+1;
      ELSE
         CountFailure:=TRUE;
      END IF;
      SysTimeToRepair:=SimTime-LastUpDownChange;  
      IF SysRepTimeFile AND StatsStarted
         ASK RepTimeStream TO WriteReal(SysTimeToRepair,12,6);  
         ASK RepTimeStream TO WriteLn;   
      END IF;
      IF ((termType=2) AND (NOT FEVmode))    
         IF statusBarOn
            ASK window TO ShowStatus(2,INTTOSTR(termCounter) + " system failure(s)");
         END IF;
         IF ((termCounter>0) AND (termCounter=TRUNC(StartStats)))
            TELL System ResetAllStatistics;
         END IF;
         IF (termCounter=TRUNC(StopCriteria)) 
            TELL System TO CallEndSimulation(FALSE,TRUE) IN 0.0;  
         END IF;
      END IF;
      LastUpDownChange:=SimTime;
   END IF;
END PROCEDURE;   {HandleEndNodeTransition}


{=================================================================================}
{                         BLOCK STATE MANAGEMENT SECTION                          }
{=================================================================================}

{ ComputeBlockStateChanges - Calculates the state change deltas for block transitions
  
  This procedure implements the complex state change matrix that determines
  runChange, failChange, idleChange, standbyChange, and pmChange values
  based on prior and new block states and active status transitions.
  
  Parameters:
    IN  oldOpStatus     - Previous block operational status
    IN  newOpStatus     - New block operational status  
    IN  oldActiveStatus - Previous active status (Linked/Cut/Active)
    IN  newActiveStatus - New active status (Linked/Cut/Active)
    OUT runChange       - Delta for running path count (-1, 0, or 1)
    OUT failChange      - Delta for failed path count (-1, 0, or 1)
    OUT idleChange      - Delta for idle path count (-1, 0, or 1)
    OUT standbyChange   - Delta for standby path count (-1, 0, or 1)
    OUT pmChange        - Delta for PM path count (-1, 0, or 1)
    OUT incFails        - TRUE if failure count should increment
    OUT decFails        - TRUE if failure count should decrement
}
PROCEDURE ComputeBlockStateChanges(IN  oldOpStatus, newOpStatus : BlockStatusType;
                                   IN  oldActiveStatus, 
                                       newActiveStatus          : ActiveStatusType;
                                   OUT runChange, failChange, 
                                       idleChange, standbyChange,
                                       pmChange                 : INTEGER;
                                   OUT incFails, decFails       : BOOLEAN);
BEGIN
   runChange:=0;
   failChange:=0;
   idleChange:=0;
   standbyChange:=0;
   pmChange:=0;
   incFails:=FALSE;
   decFails:=FALSE;
   
   IF (((oldOpStatus=Running) OR (oldOpStatus=Standby)) AND
         ((newOpStatus=Repairing) OR (newOpStatus=Done) OR (newOpStatus=Idle) 
            OR (newOpStatus=PM) OR (newOpStatus=PMhold) OR (newOpStatus=RepHold)))
      incFails:=TRUE;
   ELSIF (((newOpStatus=Running) OR (newOpStatus=Standby)) AND
         ((oldOpStatus=Repairing) OR (oldOpStatus=Done) OR (oldOpStatus=Idle) 
            OR (oldOpStatus=PM) OR (oldOpStatus=PMhold) OR (oldOpStatus=RepHold)))
         decFails:=TRUE;
   END IF;
   
   IF ((oldActiveStatus=Linked) AND (newActiveStatus=Linked))
      {do nothing}
   ELSIF ((oldActiveStatus=Cut) AND (newActiveStatus=Cut))
      {do nothing}        
   ELSIF ((oldActiveStatus=Cut) AND (newActiveStatus=Linked))
      runChange:=1;
      failChange:=-1;
   ELSIF ((oldActiveStatus=Linked) AND (newActiveStatus=Cut))
      runChange:=-1;
      failChange:=1;
   ELSIF (oldActiveStatus=Linked)     {now Active}
       IF (newOpStatus=Running)       
          {do nothing}
       ELSIF ((newOpStatus=Repairing) OR (newOpStatus=RepHold) OR (newOpStatus=Done))
          runChange:=-1;
          failChange:=1;
       ELSIF ((newOpStatus=PM) OR (newOpStatus=PMhold))
          runChange:=-1;
          pmChange:=1;
       ELSIF (newOpStatus=Idle)
          runChange:=-1;
          idleChange:=1;
       ELSIF (newOpStatus=Standby)
          runChange:=-1;
          standbyChange:=1;
       END IF;
   ELSIF (oldActiveStatus=Cut)     {now Active}
       IF (newOpStatus=Running)       
          runChange:=1;
          failChange:=-1;
       ELSIF ((newOpStatus=Repairing) OR (newOpStatus=RepHold) OR (newOpStatus=Done))
          {do nothing}  
       ELSIF ((newOpStatus=PM) OR (newOpStatus=PMhold))
          failChange:=-1;
          pmChange:=1;
       ELSIF (newOpStatus=Idle)
          failChange:=-1;
          idleChange:=1;
       ELSIF (newOpStatus=Standby)
          failChange:=-1;
          standbyChange:=1;
       END IF;
   ELSIF (oldOpStatus=Running)     
       IF (newActiveStatus=Linked)
          {do nothing}
       ELSIF (newActiveStatus=Cut)
          runChange:=-1;
          failChange:=1;
       ELSIF ((newOpStatus=Repairing) OR (newOpStatus=RepHold) OR (newOpStatus=Done))
          runChange:=-1;
          failChange:=1;
       ELSIF ((newOpStatus=PM) OR (newOpStatus=PMhold))
          runChange:=-1;
          pmChange:=1;
       ELSIF (newOpStatus=Idle)
          runChange:=-1;
          idleChange:=1;
       ELSIF (newOpStatus=Standby)
          runChange:=-1;
          standbyChange:=1;
       END IF;
   ELSIF (oldOpStatus=Repairing)     
       IF (newActiveStatus=Linked)
          runChange:=1;
          failChange:=-1;
       ELSIF (newActiveStatus=Cut)
          {do nothing}  
       ELSIF (newOpStatus=Running)
          runChange:=1;
          failChange:=-1;
       ELSIF (newOpStatus=RepHold)
          {do nothing}  
       ELSIF (newOpStatus=Idle)
          failChange:=-1;
          idleChange:=1;
       ELSIF (newOpStatus=Standby)
          failChange:=-1;
          standbyChange:=1;
       END IF;
   ELSIF (oldOpStatus=RepHold)     
       IF (newActiveStatus=Linked)
          runChange:=1;
          failChange:=-1;
       ELSIF (newActiveStatus=Cut)
          {do nothing}  
       ELSIF (newOpStatus=Running)
          runChange:=1;
          failChange:=-1;
       ELSIF (newOpStatus=Repairing)
          {do nothing}  
       ELSIF (newOpStatus=Idle)
          failChange:=-1;
          idleChange:=1;
       ELSIF (newOpStatus=Standby)
          failChange:=-1;
          standbyChange:=1;
       END IF;
   ELSIF (oldOpStatus=PM)     
       IF (newActiveStatus=Linked)
          runChange:=1;
          pmChange:=-1;
       ELSIF (newActiveStatus=Cut)
          failChange:=1;
          pmChange:=-1;
       ELSIF (newOpStatus=Running)
          runChange:=1;
          pmChange:=-1;
       ELSIF (newOpStatus=Idle)
          idleChange:=1;
          pmChange:=-1;
       ELSIF (newOpStatus=Standby)
          standbyChange:=1;
          pmChange:=-1;
       END IF;
   ELSIF (oldOpStatus=PMhold)     
       IF (newActiveStatus=Linked)
          runChange:=1;
          pmChange:=-1;
       ELSIF (newActiveStatus=Cut)
          failChange:=1;
          pmChange:=-1;
       ELSIF (newOpStatus=PM)
          {do nothing} 
       END IF;
   ELSIF (oldOpStatus=Idle)     
       IF (newActiveStatus=Linked)
          runChange:=1;
          idleChange:=-1;
       ELSIF (newActiveStatus=Cut)
          failChange:=1;
          idleChange:=-1;
       ELSIF (newOpStatus=Running)
          runChange:=1;
          idleChange:=-1;
       ELSIF ((newOpStatus=PM) OR (newOpStatus=PMhold))
          pmChange:=1;
          idleChange:=-1;
       ELSIF (newOpStatus=Standby)
          idleChange:=-1;
          standbyChange:=1;
       END IF;
   ELSIF (oldOpStatus=Standby)     
       IF (newActiveStatus=Linked)
          runChange:=1;
          standbyChange:=-1;
       ELSIF (newActiveStatus=Cut)
          failChange:=1;
          standbyChange:=-1;
       ELSIF (newOpStatus=Running)
          runChange:=1;
          standbyChange:=-1;
       ELSIF ((newOpStatus=Repairing) OR (newOpStatus=RepHold) OR (newOpStatus=Done))
          failChange:=1;
          standbyChange:=-1;
       ELSIF ((newOpStatus=PM) OR (newOpStatus=PMhold))
          standbyChange:=-1;
          pmChange:=1;
       ELSIF (newOpStatus=Idle)
          idleChange:=1;
          standbyChange:=-1;
       END IF;
   ELSIF (oldOpStatus=Done)     
       IF (newActiveStatus=Linked)
          runChange:=1;
          failChange:=-1;
       ELSIF (newActiveStatus=Cut)
          {do nothing}        
       END IF;
   END IF; 
END PROCEDURE;   {ComputeBlockStateChanges}


{ UpdateBlockGraphics - Updates the visual representation of a block
  
  This procedure handles the graphics updates for block state changes,
  setting the appropriate outer and inner colors based on the block's
  current operational and active status.
  
  Outer color mapping (operational status):
    Running   -> LimeGreen
    Repairing -> Red
    RepHold   -> Firebrick
    PM        -> Orange
    PMhold    -> Gold
    Idle      -> Sienna
    Standby   -> Blue
    Done      -> IndianRed (or LimeGreen if runCompleted)
  
  Inner color mapping (active status):
    Linked -> White
    Cut    -> Black
    Active -> Same as outer color
  
  Parameters:
    IN block           - The block object to update
    IN newOpStatus     - The new operational status
    IN newActiveStatus - The new active status
    IN oldActiveStatus - The previous active status
}
PROCEDURE UpdateBlockGraphics(IN block : RBDBlockObj;
                              IN newOpStatus : BlockStatusType;
                              IN newActiveStatus, oldActiveStatus : ActiveStatusType);
VAR
   blockImage, innerSquare : ImageObj;
   outerColor, innerColor  : ColorType;
BEGIN
   IF GraphicsOutput
      innerSquare:= ASK block Descendant("InnerSquare", 0);
      blockImage := ASK block Descendant("BasicBlock", 601);            
      CASE newOpStatus
         WHEN Running:
            outerColor:=LimeGreen;
         WHEN Repairing:
            outerColor:=Red;
         WHEN RepHold:    
            outerColor:=Firebrick;
         WHEN PM:
            outerColor:=Orange;
         WHEN PMhold:    
            outerColor:=Gold;
         WHEN Idle:
            outerColor:=Sienna;
         WHEN Standby:                  
            outerColor:=Blue;
         WHEN Done:              
            IF NOT runCompleted
               outerColor:=IndianRed;
            ELSE
               outerColor:=LimeGreen;
            END IF;  
         OTHERWISE             
            NEW(message,1..1);
            message[1]:="Unknown block status color!     "; 
            result:=SendAlert(message,FALSE, FALSE, TRUE);
            DISPOSE(message);
      END CASE;
      ASK blockImage TO SetColor(outerColor);
      ASK blockImage TO SetTranslation(blockImage.Translation.x,blockImage.Translation.y);
      
      CASE newActiveStatus
         WHEN Linked:
            innerColor:=White;
         WHEN Cut:                                     
            innerColor:=Black;
         WHEN Active:                                     
            innerColor:=outerColor;
         OTHERWISE
            NEW(message,1..1);
            message[1]:="Unknown block active status color!     "; 
            result:=SendAlert(message,FALSE, FALSE, TRUE);
            DISPOSE(message);
      END CASE;
      
      ASK innerSquare TO SetColor(innerColor);
      IF ((oldActiveStatus=Active) AND (newActiveStatus<>Active) AND (block.parentID=activeWindow))
         ASK innerSquare TO SetHidden(FALSE); 
      ELSIF ((oldActiveStatus<>Active) AND (newActiveStatus=Active) AND (block.parentID=activeWindow))
         ASK innerSquare TO SetHidden(TRUE); 
      END IF;
      ASK block TO Draw;
   END IF;
END PROCEDURE;   {UpdateBlockGraphics}


{ UpdateBlockCostAnalysis - Updates cost tracking for block state changes
  
  This procedure accumulates costs based on time spent in each block state.
  It handles 11 different cost types and integrates with resource pool costs.
  
  Cost types tracked:
    BlockIdleCost    - Cost while idle
    BlockHoldCost    - Cost while in repair hold
    BlockRepCost     - Cost while repairing (includes fixed cost)
    BlockOpCost      - Cost while operating
    BlockSBCost      - Cost while in standby
    BlockpmHoldCost  - Cost while in PM hold
    BlockPMCost      - Cost while in PM (includes fixed cost)
    BlockDoneCost    - Cost when done
    BlockDispCost    - Disposal cost
    PoolAddCost      - Resource pool time cost
  
  Parameters:
    IN block       - The block object
    IN oldOpStatus - The status being exited
    IN newOpStatus - The new status
    IN stateTime   - Duration spent in the prior status
}
PROCEDURE UpdateBlockCostAnalysis(IN block : RBDBlockObj;
                                  IN oldOpStatus, newOpStatus : BlockStatusType;
                                  IN stateTime : REAL);
BEGIN
   IF costAnalysis
      IF oldOpStatus=Idle                   
         BlockIdleCost[block.seqNum]:=BlockIdleCost[block.seqNum]+block.idleCost*stateTime;              
      ELSIF oldOpStatus=RepHold
         BlockHoldCost[block.seqNum]:=BlockHoldCost[block.seqNum]+block.repHoldCost*stateTime; 
      ELSIF oldOpStatus=Repairing
         BlockRepCost[block.seqNum]:=BlockRepCost[block.seqNum]+block.repairingCost*stateTime+block.repFixedCost;
         IF block.numDiffRes=1                                 
            PoolAddCost[block.resPoolNum]:=PoolAddCost[block.resPoolNum]+
               stateTime*PoolArray[block.resPoolNum].costPerTime*FLOAT(block.numRes1); 
         END IF;              
         IF (block.RepWait)               
            IF EventsFile
               WriteEvents(SimTime,"Block",block.name,"Partial_Repair","RepairTime="+REALTOSTR(stateTime));
            END IF;
         END IF;
      ELSIF oldOpStatus=Running
         BlockOpCost[block.seqNum]:=BlockOpCost[block.seqNum]+block.operatingCost*stateTime;              
      ELSIF oldOpStatus=Standby
         BlockSBCost[block.seqNum]:=BlockSBCost[block.seqNum]+block.standbyCost*stateTime;                                
      ELSIF oldOpStatus=PMhold
         BlockpmHoldCost[block.seqNum]:=BlockpmHoldCost[block.seqNum]+block.pmHoldCost*stateTime;                          
      ELSIF oldOpStatus=PM
         BlockPMCost[block.seqNum]:=BlockPMCost[block.seqNum]+block.pmCost*stateTime+block.pmFixedCost;                            
         IF block.numDiffRes=1                                                    
            PoolAddCost[block.resPoolNum]:=PoolAddCost[block.resPoolNum]+
               stateTime*PoolArray[block.resPoolNum].costPerTime*FLOAT(block.numRes1PM); 
         END IF;              
      ELSIF ((oldOpStatus=Done) AND (newOpStatus=Done))
         BlockDoneCost[block.seqNum]:=block.doneCost*stateTime; 
         BlockDispCost[block.seqNum]:=block.doneFixedCost;
      ELSIF ((oldOpStatus=Done) AND (newOpStatus<>Done))
         {do nothing}
      ELSE
         NEW(message,1..1);
         message[1]:="Error in cost analysis section!     "; 
         result:=SendAlert(message,FALSE, FALSE, TRUE);
         DISPOSE(message);
      END IF;
      IF ((newOpStatus=Done) AND (oldOpStatus<>Done))
         IF runCompleted AND block.alwaysAddDoneCost
            BlockDispCost[block.seqNum]:=block.doneFixedCost;               
         END IF;  
      END IF;
   END IF;
END PROCEDURE;   {UpdateBlockCostAnalysis}


{ UpdateBlockWeakAnalysis - Updates time-in-state statistics for weak link analysis
  
  This procedure accumulates time spent in each block state for weak link
  analysis. It also tracks mission success status.
  
  Time accumulators:
    BlockRunTime     - Time in Running state
    BlockRepairTime  - Time in Repairing state
    BlockRepHoldTime - Time in RepHold state
    BlockPMTime      - Time in PM state
    BlockPMHoldTime  - Time in PMhold state
    BlockIdleTime    - Time in Idle state
    BlockStandbyTime - Time in Standby state
    BlockDoneTime    - Time in Done state
  
  Parameters:
    IN block       - The block object
    IN oldOpStatus - The status being exited
    IN newOpStatus - The new status
    IN stateTime   - Duration spent in the prior status
    IN comment     - Comment string for the state change
}
PROCEDURE UpdateBlockWeakAnalysis(IN block : RBDBlockObj;
                                  IN oldOpStatus, newOpStatus : BlockStatusType;
                                  IN stateTime : REAL;
                                  IN comment : STRING);
BEGIN
   IF weakAnalysis
      CASE oldOpStatus
         WHEN Running:
            BlockRunTime[block.seqNum]:=BlockRunTime[block.seqNum]+stateTime;
         WHEN Repairing:
            BlockRepairTime[block.seqNum]:=BlockRepairTime[block.seqNum]+stateTime;
         WHEN RepHold:    
            BlockRepHoldTime[block.seqNum]:=BlockRepHoldTime[block.seqNum]+stateTime;
         WHEN PM:
            BlockPMTime[block.seqNum]:=BlockPMTime[block.seqNum]+stateTime;
         WHEN PMhold:    
            BlockPMHoldTime[block.seqNum]:=BlockPMHoldTime[block.seqNum]+stateTime;
         WHEN Idle:
            BlockIdleTime[block.seqNum]:=BlockIdleTime[block.seqNum]+stateTime;
         WHEN Standby:                  
            BlockStandbyTime[block.seqNum]:=BlockStandbyTime[block.seqNum]+stateTime;
         WHEN Done:
            BlockDoneTime[block.seqNum]:=BlockDoneTime[block.seqNum]+stateTime;  
         OTHERWISE             
            NEW(message,1..1);
            message[1]:="Unknown block status for Weak Link Analysis!     "; 
            result:=SendAlert(message,FALSE, FALSE, TRUE);
            DISPOSE(message);
      END CASE; 
      IF System.missionStatus=Mission
         IF ((newOpStatus=Repairing) OR (newOpStatus=RepHold) OR (newOpStatus=PM) OR
             (newOpStatus=PMhold) OR (newOpStatus=Done))
            IF comment<>"End_sim"
               blockMissionBool[block.seqNum]:=FALSE;
            END IF;   
         END IF;    
      END IF;    
   END IF;
END PROCEDURE;   {UpdateBlockWeakAnalysis}


{ WriteBlockEventLog - Writes block state change events to the event log
  
  This procedure handles event logging for block state changes, formatting
  the status and active status into appropriate strings for the log.
  
  Parameters:
    IN block           - The block object
    IN newOpStatus     - The new operational status
    IN newActiveStatus - The new active status
    IN comment         - Comment string for the event
}
PROCEDURE WriteBlockEventLog(IN block : RBDBlockObj;
                             IN newOpStatus : BlockStatusType;
                             IN newActiveStatus : ActiveStatusType;
                             IN comment : STRING);
VAR
   activeString, statusString, actionString, commentString : STRING;
BEGIN
   IF EventsFile  
      CASE newActiveStatus
         WHEN Cut:
            activeString:="Cut";
         WHEN Linked:
            activeString:="Linked";
         WHEN Active:
            activeString:="Active";
      END CASE;
      CASE newOpStatus
         WHEN Running:
            statusString:="Good";
         WHEN Repairing:
            statusString:="Repairing";
         WHEN RepHold:    
            statusString:="RepHold";
         WHEN PM:
            statusString:="PM";
         WHEN PMhold:    
            statusString:="pmHold";
         WHEN Idle:
            statusString:="Idle";
         WHEN Standby:                  
            statusString:="Standby";
         WHEN Done:
            statusString:="Done";
         OTHERWISE             
            NEW(message,1..1);
            message[1]:="Unknown block status color!     "; 
            result:=SendAlert(message,FALSE, FALSE, TRUE);
            DISPOSE(message);
      END CASE;
      commentString:=comment;
      IF newActiveStatus=Active
          actionString:=statusString;
          IF newOpStatus=Running
             commentString:=commentString+"Stress="+REALTOSTR(PhaseStress);
          END IF;
      ELSE
         actionString:=activeString;
      END IF;
      IF (comment<>"Back_To_GUI")
         IF commentString<>""
            WriteEvents(SimTime,"Block",block.name,actionString,commentString);
         ELSE
            WriteEvents(SimTime,"Block",block.name,actionString,"change_block_state");
         END IF;   
      END IF;
   END IF;
END PROCEDURE;   {WriteBlockEventLog}


{ UpdateBlockFailureCount - Updates the global and hierarchy failure counts
  
  This procedure increments or decrements the NumCurrentlyFailed counter
  and updates the parent hierarchy's failure count when a block transitions
  to or from a failed state.
  
  Parameters:
    IN block    - The block object
    IN incFails - TRUE to increment failure count
    IN decFails - TRUE to decrement failure count
}
PROCEDURE UpdateBlockFailureCount(IN block : RBDBlockObj;
                                  IN incFails, decFails : BOOLEAN);
VAR
   tempHier : RBDHierObj;
BEGIN
   IF incFails
      INC(NumCurrentlyFailed);
      IF block.parentID>0              
         tempHier := ASK root Child("RBDHier", block.parentID);  
         ASK tempHier TO IncNumFailed;
      END IF;
   END IF;
   IF decFails
      DEC(NumCurrentlyFailed);
      IF block.parentID>0              
         tempHier := ASK root Child("RBDHier", block.parentID);  
         ASK tempHier TO DecNumFailed;
      END IF;
   END IF;
END PROCEDURE;   {UpdateBlockFailureCount}


{ HandleBlockColdDependency - Handles cold standby dependency for blocks
  
  This procedure manages the special case where a block with cold dependency
  transitions to Running state while its parent node may need to go to standby.
  It adds the affected node to ColdChangeGroup for batch processing.
  
  Parameters:
    IN block           - The block object
    IN oldActiveStatus - Previous active status
    IN newActiveStatus - New active status
    IN newOpStatus     - New operational status
}
PROCEDURE HandleBlockColdDependency(IN block : RBDBlockObj;
                                    IN oldActiveStatus, newActiveStatus : ActiveStatusType;
                                    IN newOpStatus : BlockStatusType);
VAR
   tempNode : RBDNodeObj;
BEGIN
   IF ((oldActiveStatus=newActiveStatus) AND (oldActiveStatus<>Active))  
      {block's status changed while Cut or Linked}
      IF (block.coldDep AND (newOpStatus=Running))  {Block may need to go to standby}
         tempNode := ASK window Descendant("RBDNode", block.EFPAnode);                       
         coldsAffected:=TRUE;
         IF NOT (ColdChangeGroup.Includes(tempNode)) 
            ASK ColdChangeGroup TO Add(tempNode);
         END IF;
      END IF;
   END IF;
END PROCEDURE;   {HandleBlockColdDependency}


{=================================================================================}
{                         VALIDATION PROCEDURES                                   }
{=================================================================================}

{ ValidateStateChangeDeltas - Validates that state change deltas sum correctly
  
  This procedure checks that the computed state change deltas are valid.
  The sum of absolute values should equal 2 (one increment and one decrement)
  or 0 (no change).
  
  Parameters:
    IN runChange, failChange, idleChange, standbyChange, pmChange - Delta values
  
  Returns:
    TRUE if deltas are valid, FALSE otherwise
}
PROCEDURE ValidateStateChangeDeltas(IN runChange, failChange, idleChange,
                                    standbyChange, pmChange : INTEGER) : BOOLEAN;
VAR
   sumAbs : INTEGER;
BEGIN
   sumAbs := ABS(runChange)+ABS(failChange)+ABS(idleChange)+ABS(standbyChange)+ABS(pmChange);
   IF ((sumAbs=2) OR (sumAbs=0))
      RETURN TRUE;
   ELSE
      NEW(message,1..1);
      message[1]:="Error in state change calculation!     "; 
      result:=SendAlert(message,FALSE, FALSE, TRUE);
      DISPOSE(message);
      RETURN FALSE;
   END IF;
END PROCEDURE;   {ValidateStateChangeDeltas}
