
{++++++++++++++++++++++++++++++++++++++RAPTOR++++++++++++++++++++++++++++++++++++++}
{+                                                                                +}
{+  Module : PathCalculator                                                       +}
{+  Part of: SimulationEngine                                                     +}
{+  Purpose: EFPA/NRBD path calculation algorithms                                +}
{+                                                                                +}
{+  Description: This module extracts and organizes path calculation algorithms   +}
{+               from RunEFPA.mod and the TestFail method into a unified          +}
{+               interface. It handles:                                           +}
{+               - NRBD (Node Reliability Block Diagram) calculations             +}
{+               - EFPA (Effective Flow Path Analysis) calculations               +}
{+               - TestFail recursive failure simulation with loop detection      +}
{+               - Capacity analysis and flow path calculations                   +}
{+               - Hierarchy IN/OUT node adjustments                              +}
{+               - Progress reporting during initialization                       +}
{+                                                                                +}
{+  Initialization Phases (as percentage complete):                               +}
{+    Phase 1: NRBD Calculation (40-60%)                                          +}
{+    Phase 2: TestFail Simulation (60-80%)                                       +}
{+    Phase 3: Hierarchy IN/OUT Adjustment (80-90%)                               +}
{+    Phase 4: Capacity Analysis (90-96%)                                         +}
{+    Phase 5: Dependency Setup (96-98%)                                          +}
{+    Phase 6: Sorting (98-100%)                                                  +}
{+                                                                                +}
{+  Global Collections Used:                                                      +}
{+    - DownstreamGroup: Links to downstream nodes during EFPA calculation        +}
{+    - PropagatedGroup: Nodes/blocks/events propagated during TestFail           +}
{+    - nodeGroup: All nodes in the system                                        +}
{+    - blockGroup: All blocks in the system                                      +}
{+    - eventGroup: All events in the system                                      +}
{+    - linkGroup: All links in the system                                        +}
{+    - capNodeGroup: Nodes involved in capacity analysis                         +}
{+    - capLinkGroup: Links involved in capacity analysis                         +}
{+                                                                                +}
{+  Global Flags Used:                                                            +}
{+    - LoopError: Set TRUE if a loop is detected during TestFail                 +}
{+    - configFrozen: Whether configuration is frozen                             +}
{+    - capacityAnalysis: Enable capacity analysis                                +}
{+    - simDetails: Enable detailed simulation logging                            +}
{+                                                                                +}
{+  Loop Detection:                                                               +}
{+    - TestElement: ID of the element being tested                               +}
{+    - LoopCheck: Counter for loop detection (error if reaches 2)                +}
{+                                                                                +}
{++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++}


{=================================================================================}
{                         NRBD CALCULATION SECTION                                }
{=================================================================================}

{ CalculateNRBDForNode - Calculates NRBD values for a single node
  
  This procedure calculates the Node Reliability Block Diagram connectivity
  for a single node. It traces paths through blocks and events to find
  the downstream nodes and links.
  
  Parameters:
    IN  node             - The node to calculate NRBD for
    IN  findLinkGroup    - Working group of links to search
    OUT NRBDDownstreamArray - Array of downstream node IDs
    OUT NRBDPathArray    - Array of path link IDs
    OUT NRBDOutNum       - Number of downstream connections
}
PROCEDURE CalculateNRBDForNode(IN node : RBDNodeObj;
                               IN findLinkGroup : QueueObj;
                               OUT NRBDDownstreamArray, NRBDPathArray : intArray;
                               OUT NRBDOutNum : INTEGER);
VAR
   j, StartElement, NextElement, priority : INTEGER;
   block                                  : RBDBlockObj;
   event                                  : RBDEventObj;
   link, tempLink                         : LinkObj;
   ToReference                            : STRING;
   lookingForNode                         : BOOLEAN;
BEGIN
   NRBDOutNum := node.EconnectOutOfNum;
   IF node.typeNode <> 3
      NEW(NRBDDownstreamArray, 1..NRBDOutNum);
      NEW(NRBDPathArray, 1..NRBDOutNum);
      
      FOR j := 1 TO NRBDOutNum 
         lookingForNode := TRUE;
         StartElement := node.Id;
         NextElement := node.connectToIds[j]; 
         ToReference := node.connectToRefs[j];
         
         IF capacityAnalysis
            link := ASK root Child("RBDLink", node.outPathsArray[j]);
            priority := link.simCapPriority;
         END IF;
         
         WHILE lookingForNode
            IF ToReference = "RBDBlock"
               block := ASK root Child("RBDBlock", NextElement);
               ASK PropagatedGroup TO Add(block);  
               StartElement := block.Id;
               NextElement := block.connectToIds[1]; 
               ToReference := block.connectToRefs[1];
            ELSIF ToReference = "RBDEvent"
               event := ASK root Child("RBDEvent", NextElement);
               ASK PropagatedGroup TO Add(event);  
               StartElement := event.Id;
               NextElement := event.connectToIds[1]; 
               ToReference := event.connectToRefs[1];
            ELSE
               lookingForNode := FALSE;   
            END IF;
         END WHILE;
         
         FOREACH tempLink IN findLinkGroup
            IF ((tempLink.EconnectTRef = "RBDBlock") OR (tempLink.EconnectTRef = "RBDEvent"))
               ASK findLinkGroup TO RemoveThis(tempLink);
            ELSIF ((tempLink.EconnectFromId = StartElement) AND (tempLink.EconnectToId = NextElement))
               link := tempLink;
               IF capacityAnalysis
                  ASK link TO SetSimCapPriority(priority);
               END IF;
               ASK findLinkGroup TO RemoveThis(tempLink);
               EXIT;
            END IF;
         END FOREACH;
         
         NRBDDownstreamArray[j] := NextElement;
         NRBDPathArray[j] := link.Id;
         
         {Set EFPA values for propagated blocks and events}
         FOREACH element IN PropagatedGroup
            IF OBJTYPENAME(element) = "RBDBlockObj"
               block := ASK root Child("RBDBlock", element.Id);              
               ASK block TO SetEFPAvalues(NextElement, link.Id); 
            ELSIF OBJTYPENAME(element) = "RBDEventObj"
               event := ASK root Child("RBDEvent", element.Id);              
               ASK event TO SetEFPAvalues(NextElement, link.Id); 
            END IF;   
            ASK PropagatedGroup TO RemoveThis(element);
         END FOREACH;
      END FOR;
      
      ASK node TO SetNRBDvalues(NRBDOutNum, NRBDDownstreamArray, NRBDPathArray);
   END IF;
END PROCEDURE;   {CalculateNRBDForNode}


{ CalculateAllNRBD - Calculates NRBD values for all nodes
  
  This procedure is Phase 1 of RunEFPA. It iterates through all nodes
  and calculates their NRBD connectivity values. Progress is reported
  from 40% to 60%.
  
  Parameters:
    INOUT completePercent - Current completion percentage
}
PROCEDURE CalculateAllNRBD(INOUT completePercent : INTEGER);
VAR
   i, newCompletePercent, NRBDOutNum      : INTEGER;
   node                                   : RBDNodeObj;
   link, tempLink                         : LinkObj;
   findLinkGroup                          : QueueObj;
   NRBDDownstreamArray, NRBDPathArray     : intArray;
BEGIN
   NEW(findLinkGroup);
   FOREACH link IN linkGroup
      ASK findLinkGroup TO Add(link);
   END FOREACH;
   
   i := 1;
   FOREACH node IN nodeGroup
      CalculateNRBDForNode(node, findLinkGroup, NRBDDownstreamArray, NRBDPathArray, NRBDOutNum);
      
      IF NRBDDownstreamArray <> NILARRAY
         DISPOSE(NRBDDownstreamArray);
      END IF;
      IF NRBDPathArray <> NILARRAY
         DISPOSE(NRBDPathArray);
      END IF;
      
      newCompletePercent := ROUND(40.0 + 20.0 * FLOAT(i) / FLOAT(totalNodes));
      IF newCompletePercent <> completePercent
         completePercent := newCompletePercent;
         ASK window TO ShowStatus(1, INTTOSTR(completePercent) + "% Complete");
      END IF;
      INC(i);
   END FOREACH;
   
   FOREACH tempLink IN findLinkGroup
      ASK findLinkGroup TO RemoveThis(tempLink);
   END FOREACH;
   ASK findLinkGroup TO ObjTerminate;
END PROCEDURE;   {CalculateAllNRBD}


{=================================================================================}
{                         TESTFAIL SIMULATION SECTION                             }
{=================================================================================}

{ ExecuteTestFail - Executes the TestFail algorithm for a node
  
  This procedure implements the recursive TestFail algorithm that simulates
  a node failure to determine the effective downstream paths. It includes
  loop detection to prevent infinite recursion.
  
  The algorithm:
  1. Checks for loop (same element tested twice)
  2. Decrements NumGoodPaths
  3. If node becomes critical (NumGoodPaths = GoodPathsRequired - 1):
     - For Start/OUT nodes: propagate to downstream nodes
     - For IN nodes: propagate to corresponding OUT node
     - For other OUT nodes: stop to prevent subsystem propagation
  
  Parameters:
    IN node      - The node to test
    IN mamaLevel - The hierarchy level of the parent
}
PROCEDURE ExecuteTestFail(IN node : RBDNodeObj; IN mamaLevel : INTEGER);
VAR
   j           : INTEGER;
   link        : LinkObj;
   tempNode    : RBDNodeObj;
   hier        : RBDHierObj;
BEGIN 
   IF node.Id = TestElement    
      INC(LoopCheck);
      IF LoopCheck = 2
         LoopError := TRUE;
         RETURN;
      END IF;
   END IF;
   
   ASK node TO SetNumGoodPaths(node.NumGoodPaths - 1);
   
   IF (node.NumGoodPaths = node.GoodPathsRequired - 1)     
      IF node.typeNode = 5
         hier := ASK root Child("RBDHier", node.parentID);
      END IF;
      
      IF ((node.typeNode = 2) OR ((node.typeNode = 5) AND ((hier.level >= mamaLevel) OR (node.Id = TestElement))))
         ASK PropagatedGroup TO Add(node);              
         IF node.EFPAtested
            FOR j := 1 TO node.EFPAConnectOut  
               link := ASK root Child("RBDLink", node.EFPAConnectPath[j]);
               ASK DownstreamGroup TO Add(link);
               tempNode := ASK root Child("RBDNode", node.EFPAConnectTo[j]);
               ExecuteTestFail(tempNode, mamaLevel); 
            END FOR;                
         ELSE
            FOR j := 1 TO node.NRBDConnectOut  
               link := ASK root Child("RBDLink", node.NRBDConnectPath[j]);
               ASK DownstreamGroup TO Add(link);
               tempNode := ASK root Child("RBDNode", node.NRBDConnectTo[j]);
               ExecuteTestFail(tempNode, mamaLevel); 
            END FOR;
         END IF; 
      ELSIF (node.typeNode = 4)
         ASK PropagatedGroup TO Add(node); 
         hier := ASK root Child("RBDHier", node.parentID);
         tempNode := ASK root Child("RBDNode", hier.outID);
         ExecuteTestFail(tempNode, mamaLevel);
      ELSIF (node.typeNode = 5)
         {stop here to keep subsystem from propagating}
      END IF;
   END IF;
END PROCEDURE;   {ExecuteTestFail}


{ CalculateEFPAForNode - Calculates EFPA values for a single node
  
  This procedure calculates the Effective Flow Path Analysis values
  for a single node by running the TestFail simulation and collecting
  the downstream links.
  
  Parameters:
    IN  node             - The node to calculate EFPA for
    OUT EFPADownstreamArray - Array of downstream node IDs
    OUT EFPAPathArray    - Array of path link IDs
    OUT EFPAOutNum       - Number of EFPA connections
    OUT loopDetected     - TRUE if a loop was detected
}
PROCEDURE CalculateEFPAForNode(IN node : RBDNodeObj;
                               OUT EFPADownstreamArray, EFPAPathArray : intArray;
                               OUT EFPAOutNum : INTEGER;
                               OUT loopDetected : BOOLEAN);
VAR
   j, mamaLevel, DownStreamNode, DownStreamLink : INTEGER;
   hier                                         : RBDHierObj;
   link                                         : LinkObj;
   tempNode, groupMember                        : RBDNodeObj;
BEGIN
   loopDetected := FALSE;
   
   IF ((node.typeNode = 2) OR (node.typeNode = 5))
      TestElement := node.Id;
      LoopCheck := 0;
      analysisType := "Full";
      ASK node TO SetNumGoodPaths(node.GoodPathsRequired);
      
      IF node.parentID <> 0
         hier := ASK root Child("RBDHier", node.parentID);
         IF node.typeNode = 5
            mamaLevel := hier.level;
         ELSE
            mamaLevel := hier.level + 1;
         END IF;
      ELSE
         mamaLevel := 0;
      END IF;
      
      ExecuteTestFail(node, mamaLevel);
      
      IF LoopError
         loopDetected := TRUE;
         FOREACH link IN DownstreamGroup
            ASK DownstreamGroup TO RemoveThis(link);
         END FOREACH;
         FOREACH groupMember IN PropagatedGroup
            ASK PropagatedGroup TO RemoveThis(groupMember);
         END FOREACH;
         RETURN;
      END IF;
      
      {Remove links to nodes that were propagated}
      FOREACH link IN DownstreamGroup
         tempNode := ASK root Child("RBDNode", link.EconnectToId);
         IF (PropagatedGroup.Includes(tempNode))
            ASK DownstreamGroup TO RemoveThis(link);
         END IF;
      END FOREACH;
      
      EFPAOutNum := DownstreamGroup.numberIn;
      NEW(EFPADownstreamArray, 1..EFPAOutNum);
      NEW(EFPAPathArray, 1..EFPAOutNum);
      
      j := 1;
      FOREACH link IN DownstreamGroup
         DownStreamNode := link.EconnectToId;
         DownStreamLink := link.Id;
         EFPADownstreamArray[j] := DownStreamNode;
         EFPAPathArray[j] := DownStreamLink;
         INC(j);
      END FOREACH;
      
      ASK node TO SetEFPAvalues(EFPAOutNum, EFPADownstreamArray, EFPAPathArray);
      ASK node TO SetEFPAtested(TRUE);
      
      {Reset NumGoodPaths for all nodes}
      FOREACH tempNode IN nodeGroup 
         ASK tempNode TO SetNumGoodPaths(tempNode.EconnectIntoNum);
      END FOREACH;
      
      {Clean up groups}
      FOREACH link IN DownstreamGroup
         ASK DownstreamGroup TO RemoveThis(link);
      END FOREACH;
      FOREACH groupMember IN PropagatedGroup
         ASK PropagatedGroup TO RemoveThis(groupMember);
      END FOREACH;
   END IF;
END PROCEDURE;   {CalculateEFPAForNode}


{ CalculateAllEFPA - Calculates EFPA values for all nodes
  
  This procedure is Phase 2 of RunEFPA. It iterates through all nodes
  and calculates their EFPA values using TestFail simulation.
  Progress is reported from 60% to 80%.
  
  Parameters:
    INOUT completePercent - Current completion percentage
    OUT   LoopID          - Sequence number of node with loop (if any)
  
  Returns:
    TRUE if successful, FALSE if loop detected
}
PROCEDURE CalculateAllEFPA(INOUT completePercent : INTEGER;
                           OUT LoopID : INTEGER) : BOOLEAN;
VAR
   i, newCompletePercent, EFPAOutNum     : INTEGER;
   node                                  : RBDNodeObj;
   EFPADownstreamArray, EFPAPathArray    : intArray;
   loopDetected                          : BOOLEAN;
BEGIN
   LoopID := 0;
   i := 1;
   
   FOREACH node IN nodeGroup
      CalculateEFPAForNode(node, EFPADownstreamArray, EFPAPathArray, EFPAOutNum, loopDetected);
      
      IF loopDetected
         LoopID := node.seqNum;
         RETURN FALSE;
      END IF;
      
      IF EFPADownstreamArray <> NILARRAY
         DISPOSE(EFPADownstreamArray);
      END IF;
      IF EFPAPathArray <> NILARRAY
         DISPOSE(EFPAPathArray);
      END IF;
      
      newCompletePercent := ROUND(60.0 + 20.0 * FLOAT(i) / FLOAT(totalNodes));
      IF newCompletePercent <> completePercent
         completePercent := newCompletePercent;
         ASK window TO ShowStatus(1, INTTOSTR(completePercent) + "% Complete");
      END IF;
      INC(i);
   END FOREACH;
   
   RETURN TRUE;
END PROCEDURE;   {CalculateAllEFPA}


{=================================================================================}
{                    HIERARCHY IN/OUT NODE ADJUSTMENT                             }
{=================================================================================}

{ AdjustBlockHierarchyEFPA - Adjusts EFPA for blocks connected to IN nodes
  
  This procedure is Phase 3a of RunEFPA. It fixes blocks that are connected
  to IN nodes by changing their EFPA to reference the corresponding OUT node.
  Progress is reported from 80% to 89%.
  
  Parameters:
    INOUT completePercent - Current completion percentage
}
PROCEDURE AdjustBlockHierarchyEFPA(INOUT completePercent : INTEGER);
VAR
   i, newCompletePercent : INTEGER;
   block                 : RBDBlockObj;
   node                  : RBDNodeObj;
   hier                  : RBDHierObj;
BEGIN
   i := 1;
   FOREACH block IN blockGroup
      node := ASK root Child("RBDNode", block.EFPAnode);   
      IF node.typeNode = 4                                    {an IN node}
         hier := ASK root Child("RBDHier", node.parentID);  
         node := ASK root Child("RBDNode", hier.outID);       {the OUT node}
         ASK block TO SetEFPAvalues(node.EFPAConnectTo[1], node.EFPAConnectPath[1]);
         node := ASK root Child("RBDNode", node.EFPAConnectTo[1]);  {the OUT node's EFPA node}
      END IF;
      
      newCompletePercent := ROUND(80.0 + 9.0 * FLOAT(i) / FLOAT(totalBlocks));
      IF newCompletePercent <> completePercent
         completePercent := newCompletePercent;
         ASK window TO ShowStatus(1, INTTOSTR(completePercent) + "% Complete");
      END IF;
      INC(i);
   END FOREACH;
END PROCEDURE;   {AdjustBlockHierarchyEFPA}


{ AdjustEventHierarchyEFPA - Adjusts EFPA for events connected to IN nodes
  
  This procedure is Phase 3b of RunEFPA. It fixes events that are connected
  to IN nodes by changing their EFPA to reference the corresponding OUT node.
  Progress is reported from 89% to 90%.
  
  Parameters:
    INOUT completePercent - Current completion percentage
}
PROCEDURE AdjustEventHierarchyEFPA(INOUT completePercent : INTEGER);
VAR
   i, newCompletePercent : INTEGER;
   event                 : RBDEventObj;
   node                  : RBDNodeObj;
   hier                  : RBDHierObj;
BEGIN
   i := 1;
   FOREACH event IN eventGroup
      node := ASK root Child("RBDNode", event.EFPAnode);   
      IF node.typeNode = 4                                    {an IN node}
         hier := ASK root Child("RBDHier", node.parentID);  
         node := ASK root Child("RBDNode", hier.outID);       {the OUT node}
         ASK event TO SetEFPAvalues(node.EFPAConnectTo[1], node.EFPAConnectPath[1]);
         node := ASK root Child("RBDNode", node.EFPAConnectTo[1]);  {the OUT node's EFPA node}
      END IF;
      
      newCompletePercent := ROUND(89.0 + 1.0 * FLOAT(i) / FLOAT(totalEvents));
      IF newCompletePercent <> completePercent
         completePercent := newCompletePercent;
         ASK window TO ShowStatus(1, INTTOSTR(completePercent) + "% Complete");
      END IF;
      INC(i);
   END FOREACH;
END PROCEDURE;   {AdjustEventHierarchyEFPA}


{=================================================================================}
{                         CAPACITY ANALYSIS SECTION                               }
{=================================================================================}

{ FindCapacityPaths - Finds capacity paths for a node
  
  This procedure implements the FindCapPaths algorithm that determines
  the downstream capacity nodes and links for capacity analysis.
  
  Parameters:
    IN node     - The node to find capacity paths for
    IN priority - The priority value to propagate
}
PROCEDURE FindCapacityPaths(IN node : RBDNodeObj; IN priority : INTEGER);
VAR
   i           : INTEGER;
   link        : LinkObj;
   tempNode    : RBDNodeObj;
BEGIN
   ASK node TO SetCapTested(TRUE);
   ASK PropagatedGroup TO Add(node);
   
   FOR i := 1 TO node.NRBDConnectOut
      tempNode := ASK root Child("RBDNode", node.NRBDConnectTo[i]);
      link := ASK root Child("RBDLink", node.NRBDConnectPath[i]);
      
      IF node.Id = TestElement 
         priority := link.simCapPriority;
      END IF;
      
      IF (((NOT tempNode.fullFlow) OR (NOT tempNode.anyPath)) OR (tempNode.typeNode = 3))
         IF (NOT DownstreamGroup.Includes(link)) 
            ASK DownstreamGroup TO Add(link);
            ASK link TO SetSimCapPriority(priority);
         END IF;
      ELSE
         IF (NOT tempNode.capTested)
            FindCapacityPaths(tempNode, priority);
         END IF;    
      END IF;
   END FOR;
END PROCEDURE;   {FindCapacityPaths}


{ CalculateCapacityForNode - Calculates capacity values for a single node
  
  This procedure calculates the capacity analysis values for a single node
  by finding all downstream capacity nodes and links.
  
  Parameters:
    IN  node              - The node to calculate capacity for
    OUT CapDownstreamArray - Array of downstream node IDs
    OUT CapPathArray      - Array of path link IDs
    OUT CapOutNum         - Number of capacity connections
}
PROCEDURE CalculateCapacityForNode(IN node : RBDNodeObj;
                                   OUT CapDownstreamArray, CapPathArray : intArray;
                                   OUT CapOutNum : INTEGER);
VAR
   j, DownStreamNode, DownStreamLink : INTEGER;
   link                              : LinkObj;
   tempNode                          : RBDNodeObj;
BEGIN
   IF (node.typeNode = 3)
      ASK node TO SetCapNode(TRUE);            
      INC(totalCapNodes); 
   ELSIF ((node.typeNode = 1) OR (NOT node.fullFlow) OR (NOT node.anyPath))  
      ASK node TO SetCapNode(TRUE);
      INC(totalCapNodes);
      TestElement := node.Id;
      
      FindCapacityPaths(node, 0);
      
      CapOutNum := DownstreamGroup.numberIn;
      NEW(CapDownstreamArray, 1..CapOutNum);
      NEW(CapPathArray, 1..CapOutNum);
      
      j := 1;
      FOREACH link IN DownstreamGroup
         DownStreamNode := link.EconnectToId;
         DownStreamLink := link.Id;
         CapDownstreamArray[j] := DownStreamNode;
         CapPathArray[j] := DownStreamLink;
         INC(j);
         ASK DownstreamGroup TO RemoveThis(link);
         IF NOT capLinkGroup.Includes(link)
            ASK capLinkGroup TO Add(link);
         END IF;
      END FOREACH;
      
      ASK node TO SetCapValues(CapOutNum, CapDownstreamArray, CapPathArray);
   END IF;
   
   {Clean up PropagatedGroup}
   FOREACH tempNode IN PropagatedGroup
      ASK tempNode TO SetCapTested(FALSE);               
      ASK PropagatedGroup TO RemoveThis(tempNode);
   END FOREACH;
   
   IF node.capNode
      ASK capNodeGroup TO Add(node);
   END IF;
END PROCEDURE;   {CalculateCapacityForNode}


{ CalculateAllCapacity - Calculates capacity values for all nodes
  
  This procedure is Phase 4 of RunEFPA. It iterates through all nodes
  and calculates their capacity analysis values.
  Progress is reported from 90% to 94%.
  
  Parameters:
    INOUT completePercent - Current completion percentage
}
PROCEDURE CalculateAllCapacity(INOUT completePercent : INTEGER);
VAR
   i, newCompletePercent, CapOutNum      : INTEGER;
   node                                  : RBDNodeObj;
   CapDownstreamArray, CapPathArray      : intArray;
BEGIN
   totalCapNodes := 0;
   i := 1;
   
   FOREACH node IN nodeGroup
      CalculateCapacityForNode(node, CapDownstreamArray, CapPathArray, CapOutNum);
      
      IF CapDownstreamArray <> NILARRAY
         DISPOSE(CapDownstreamArray);
      END IF;
      IF CapPathArray <> NILARRAY
         DISPOSE(CapPathArray);
      END IF;
      
      newCompletePercent := ROUND(90.0 + 4.0 * FLOAT(i) / FLOAT(totalNodes));
      IF newCompletePercent <> completePercent
         completePercent := newCompletePercent;
         ASK window TO ShowStatus(1, INTTOSTR(completePercent) + "% Complete");
      END IF;
      INC(i);
   END FOREACH;
END PROCEDURE;   {CalculateAllCapacity}


{ SetFlowValues - Sets simulation flow values for capacity nodes
  
  This procedure sets the nominal and maximum flow values for links
  connected to capacity nodes based on the flow configuration.
  Progress is reported from 94% to 96%.
  
  Parameters:
    INOUT completePercent - Current completion percentage
}
PROCEDURE SetFlowValues(INOUT completePercent : INTEGER);
VAR
   i, j, newCompletePercent, flowShare, nominalFlow, maximumFlow : INTEGER;
   node                                                          : RBDNodeObj;
   link                                                          : LinkObj;
BEGIN
   i := 1;
   FOREACH node IN capNodeGroup
      flowShare := CEIL(FLOAT(flowGenerated) / FLOAT(node.EconnectIntoNum));
      IF node.typeNode <> 1
         FOR j := 1 TO node.EconnectIntoNum
            link := ASK root Child("RBDLink", node.inPathsArray[j]);
            IF node.fullFlow   {box on capacity db is checked}
               maximumFlow := 999999999;
               nominalFlow := 999999999;
            ELSE   {user defined flow}
               IF link.maxFlow = -1
                  maximumFlow := flowGenerated;
               ELSIF link.maxFlow = -2
                  maximumFlow := flowShare;
               ELSE
                  maximumFlow := link.maxFlow;
               END IF;
               IF link.nomFlow = -1
                  nominalFlow := maximumFlow;
               ELSIF link.nomFlow = -2              
                  nominalFlow := CEIL(FLOAT(maximumFlow) / FLOAT(node.EconnectIntoNum));
               ELSE
                  IF link.nomFlow > maximumFlow
                     nominalFlow := maximumFlow;
                  ELSE
                     nominalFlow := link.nomFlow;
                  END IF;
               END IF;
            END IF;
            ASK link TO SetSimFlowVals(nominalFlow, maximumFlow);
         END FOR;
      END IF;
      
      IF ((node.typeNode <> 3) AND (node.anyPath))
         FOR j := 1 TO node.CapConnectOut
            link := ASK root Child("RBDLink", node.CapConnectPath[j]);
            ASK link TO SetSimCapPriority(j);
         END FOR;
      END IF;
      
      newCompletePercent := ROUND(94.0 + 2.0 * FLOAT(i) / FLOAT(capNodeGroup.numberIn));
      IF newCompletePercent <> completePercent
         completePercent := newCompletePercent;
         ASK window TO ShowStatus(1, INTTOSTR(completePercent) + "% Complete");
      END IF;
      INC(i);
   END FOREACH;
END PROCEDURE;   {SetFlowValues}


{=================================================================================}
{                    DEPENDENCY LINK SETUP SECTION                                }
{=================================================================================}

{ SetupDependencyLinks - Sets up sister link relationships
  
  This procedure is Phase 5 of RunEFPA. It establishes the DepLink
  relationships between links that connect to blocks/events and their
  corresponding EFPA links.
  Progress is reported from 96% to 98%.
  
  Parameters:
    INOUT completePercent - Current completion percentage
}
PROCEDURE SetupDependencyLinks(INOUT completePercent : INTEGER);
VAR
   i, newCompletePercent : INTEGER;
   block                 : RBDBlockObj;
   event                 : RBDEventObj;
   link, sisterLink      : LinkObj;
BEGIN
   i := 1;
   FOREACH link IN linkGroup
      ASK link TO SetDepLink(0);
      IF (link.EconnectTRef = "RBDBlock")
         block := ASK root Child("RBDBlock", link.EconnectToId);
         sisterLink := ASK root Child("RBDLink", block.EFPAlink);
         ASK link TO SetDepLink(block.EFPAlink);
         ASK sisterLink TO AddFamilyMember(link);           
      ELSIF (link.EconnectTRef = "RBDEvent")
         event := ASK root Child("RBDEvent", link.EconnectToId);
         sisterLink := ASK root Child("RBDLink", event.EFPAlink);
         ASK link TO SetDepLink(event.EFPAlink);
         ASK sisterLink TO AddFamilyMember(link);           
      END IF; 
      
      newCompletePercent := ROUND(96.0 + 2.0 * FLOAT(i) / FLOAT(totalLinks));
      IF newCompletePercent <> completePercent
         completePercent := newCompletePercent;
         ASK window TO ShowStatus(1, INTTOSTR(completePercent) + "% Complete");
      END IF;
      INC(i);
   END FOREACH;
END PROCEDURE;   {SetupDependencyLinks}


{=================================================================================}
{                    SORTING SECTION                                              }
{=================================================================================}

{ SortAllCollections - Sorts all element collections
  
  This procedure is Phase 6 of RunEFPA. It sorts blocks, events,
  hierarchies, and nodes for efficient simulation processing.
  Progress is reported from 98% to 100%.
}
PROCEDURE SortAllCollections;
BEGIN
   ASK window TO ShowStatus(1, "98% complete"); 
   IF totalBlocks > 0          
      SortBlocks;
   END IF; 
   IF totalEvents > 0
      SortEvents;
   END IF;
   IF totalHiers > 0
      SortHiers;
   END IF;   
   ASK window TO ShowStatus(1, "99% complete");     
   SortNodes;  
   ASK window TO ShowStatus(1, "100% complete");
END PROCEDURE;   {SortAllCollections}


{=================================================================================}
{                    MAIN RUNEFPA ENTRY POINT                                     }
{=================================================================================}

{ InitializePathCalculations - Main entry point for path calculations
  
  This procedure is the main entry point for the RunEFPA algorithm.
  It orchestrates all six phases of the initialization process.
  
  Parameters:
    INOUT LoopID - Returns the sequence number of a node with a loop (if any)
  
  Returns:
    TRUE if successful, FALSE if a loop was detected
}
PROCEDURE InitializePathCalculations(INOUT LoopID : INTEGER) : BOOLEAN;
VAR
   completePercent : INTEGER;
BEGIN
   completePercent := 40;
   LoopError := FALSE;
   LoopID := 0;
   
   {Initialize global groups}
   NEW(DownstreamGroup);   
   NEW(PropagatedGroup);
   
   {Initialize nodes}
   FOREACH node IN nodeGroup
      ASK node TO SetGoodPathsRequired(1);
      ASK node TO SetNumGoodPaths(node.EconnectIntoNum);
      ASK node TO SetEFPAtested(FALSE);
      IF capacityAnalysis
         ASK node TO SetCapNode(FALSE);
         ASK node TO SetCapTested(FALSE);
      END IF;
   END FOREACH;
   
   IF ((NOT configFrozen) OR capacityAnalysis)
      {Phase 1: NRBD Calculation (40-60%)}
      CalculateAllNRBD(completePercent);
      
      {Phase 2: TestFail Simulation (60-80%)}
      IF NOT CalculateAllEFPA(completePercent, LoopID)
         {Loop detected - clean up and return}
         ASK DownstreamGroup TO ObjTerminate;
         ASK PropagatedGroup TO ObjTerminate;
         RETURN FALSE;
      END IF;
   END IF;
   
   {Phase 3: Hierarchy IN/OUT Adjustment (80-90%)}
   AdjustBlockHierarchyEFPA(completePercent);
   AdjustEventHierarchyEFPA(completePercent);
   ASK window TO ShowStatus(1, "90% complete");
   
   IF NOT LoopError
      {Phase 4: Capacity Analysis (90-96%)}
      IF capacityAnalysis
         CalculateAllCapacity(completePercent);
      END IF;
      completePercent := 94;
      ASK window TO ShowStatus(1, "94% complete");
      
      {Set flow values for capacity nodes}
      IF capacityAnalysis
         SetFlowValues(completePercent);
      END IF;
      completePercent := 96;
      ASK window TO ShowStatus(1, "96% complete");
      
      {Phase 5: Dependency Link Setup (96-98%)}
      SetupDependencyLinks(completePercent);
      
      {Phase 6: Sorting (98-100%)}
      SortAllCollections;
   END IF;
   
   {Clean up}
   ASK DownstreamGroup TO ObjTerminate;
   ASK PropagatedGroup TO ObjTerminate;
   ASK window TO ShowStatus(0, ""); 
   ASK window TO ShowStatus(1, "");
   
   RETURN TRUE;
END PROCEDURE;   {InitializePathCalculations}


{=================================================================================}
{                    UTILITY PROCEDURES                                           }
{=================================================================================}

{ WriteSimDetails - Writes simulation details to the log file
  
  This procedure writes detailed simulation information to the
  simDetails.TXT file when simDetails flag is enabled.
  
  Parameters:
    IN message - The message to write
}
PROCEDURE WriteSimDetails(IN message : STRING);
BEGIN
   IF simDetails 
      ASK simDetailsStream TO WriteString(message);   
      ASK simDetailsStream TO WriteLn; 
   END IF;
END PROCEDURE;   {WriteSimDetails}


{ OpenSimDetailsFile - Opens the simulation details file
  
  This procedure opens the simDetails.TXT file for appending
  when simDetails flag is enabled.
}
PROCEDURE OpenSimDetailsFile;
BEGIN
   IF simDetails 
      ASK simDetailsStream TO Open("simDetails.TXT", Append);
      ASK simDetailsStream TO WriteString("Beginning Procedure RunEFPA......");   
      ASK simDetailsStream TO WriteLn; 
      ASK simDetailsStream TO WriteLn; 
   END IF;
END PROCEDURE;   {OpenSimDetailsFile}


{ CloseSimDetailsFile - Closes the simulation details file
  
  This procedure closes the simDetails.TXT file when simDetails
  flag is enabled.
}
PROCEDURE CloseSimDetailsFile;
BEGIN
   IF simDetails 
      ASK simDetailsStream TO Close; 
   END IF;
END PROCEDURE;   {CloseSimDetailsFile}
