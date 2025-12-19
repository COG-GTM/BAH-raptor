
{++++++++++++++++++++++++++++++++++++++RAPTOR++++++++++++++++++++++++++++++++++++++}
{+                                                                                +}
{+  Module : DependencyPropagator                                                 +}
{+  Part of: SimulationEngine                                                     +}
{+  Purpose: Consolidated dependency propagation algorithms                       +}
{+                                                                                +}
{+  Description: This module extracts and organizes dependency propagation        +}
{+               algorithms from BackFlowDependencies.mod and ResendBackFlow.mod  +}
{+               into a unified interface. It handles:                            +}
{+               - Backward dependency propagation through the network            +}
{+               - Probabilistic dependency actions (GoIdle, DoNothing, GoToPM,   +}
{+                 InducedFailure)                                                +}
{+               - Batch re-evaluation of dependencies                            +}
{+               - FEV mode special handling                                      +}
{+               - Cold standby dependency integration                            +}
{+                                                                                +}
{+  Global Collections Used:                                                      +}
{+    - BlockDepGroup: Blocks dependent on the triggering object                  +}
{+    - NodeDepGroup: Nodes dependent on the triggering object                    +}
{+    - EventDepGroup: Events dependent on the triggering object                  +}
{+    - FevDepGroup: Blocks in FEV dependency mode                                +}
{+    - blockHasDepsGroup: All blocks that have dependencies                      +}
{+    - eventHasDepsGroup: All events that have dependencies                      +}
{+    - nodeHasDepsGroup: All nodes that have dependencies                        +}
{+    - BlockTrigger: Triggers for block state synchronization                    +}
{+                                                                                +}
{+  Global Flags Used:                                                            +}
{+    - specialBackFlow: Alternate backflow behavior during ResendBackFlow        +}
{+    - FEVmode: Failure Event Vector mode flag                                   +}
{+    - simInProgress: Simulation running flag                                    +}
{+    - activePhases: Number of active mission phases                             +}
{+                                                                                +}
{+  Dependency Action Probabilities:                                              +}
{+    - DepIdlePerc: Probability of GoIdle action                                 +}
{+    - DepNothingPerc: Probability of DoNothing action                           +}
{+    - DepPMPerc: Probability of GoToPM action                                   +}
{+    - DepFailPerc: Probability of InducedFailure action                         +}
{+    (These must sum to 100%)                                                    +}
{+                                                                                +}
{++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++}


{=================================================================================}
{                    DEPENDENCY ACTION DETERMINATION                              }
{=================================================================================}

{ DetermineDependencyAction - Determines the action to take for a dependent block
  
  This procedure implements the probabilistic dependency action selection.
  When a dependency source fails, this determines how the dependent block
  should respond based on the configured percentages.
  
  Actions:
    GoIdle         - Block goes to Idle state
    DoNothing      - Block continues operation despite dependency failure
    GoToPM         - Block enters Preventive Maintenance
    InducedFailure - Block fails due to dependency failure
  
  If any single percentage is 100%, that action is taken deterministically.
  Otherwise, a random draw determines the action based on the cumulative
  probability distribution.
  
  Parameters:
    IN  block      - The dependent block
    OUT action     - The determined action string
}
PROCEDURE DetermineDependencyAction(IN block : RBDBlockObj; OUT action : STRING);
VAR
   depVals  : realArray;
   depDraw  : REAL;
BEGIN
   IF (block.DepIdlePerc=100.)
      action:="GoIdle";
   ELSIF (block.DepNothingPerc = 100.)  
      action:="DoNothing";
   ELSIF (block.DepPMPerc = 100.)  
      action:="GoToPM";
   ELSIF (block.DepFailPerc = 100.)
      action:="InducedFailure";
   ELSE   {draw number to determine induced state} 
      NEW(depVals,1..2);
      depVals[1]:=0.0;
      depVals[2]:=1.0;
      GetStream(block.failStream,"Fail",block.seqNum,randStream);
      ASK randStream TO DrawNumber(10,depVals,block.name,depDraw);
      depDraw:=depDraw*100.;
      IF (depDraw < block.DepNothingPerc)
         action:="DoNothing";
      ELSIF (depDraw < (block.DepNothingPerc + block.DepIdlePerc))
         action:="GoIdle";
      ELSIF (depDraw < (block.DepNothingPerc+block.DepIdlePerc+block.DepPMPerc))   
         action:="GoToPM";
      ELSE
         action:="InducedFailure";
      END IF;  
      DISPOSE(depVals);
   END IF;
END PROCEDURE;   {DetermineDependencyAction}


{ ExecuteGoIdleAction - Executes the GoIdle dependency action
  
  This procedure handles the GoIdle action for a dependent block.
  It sets the interrupt reason, changes the block state to Idle,
  and triggers the appropriate interrupt or release.
  
  Parameters:
    IN block - The dependent block to put into Idle state
}
PROCEDURE ExecuteGoIdleAction(IN block : RBDBlockObj);
BEGIN
   ASK block TO SetInterruptReason("Dependence_Idle");
   ASK block TO ChangeBlockState(Idle,block.activeStatus,"Dependence"); 
   IF block.FailWait
      Interrupt(block,"Run");
   ELSIF block.ZeroWait
      ASK BlockTrigger[block.seqNum] TO Release;
   END IF;
END PROCEDURE;   {ExecuteGoIdleAction}


{ ExecuteGoToPMAction - Executes the GoToPM dependency action
  
  This procedure handles the GoToPM action for a dependent block.
  In normal mode, it triggers PM if the block uses PM and conditions allow.
  In specialBackFlow mode, it restores the block based on defDepStateIdle.
  
  Parameters:
    IN block - The dependent block
}
PROCEDURE ExecuteGoToPMAction(IN block : RBDBlockObj);
BEGIN
   IF specialBackFlow
      IF block.InterruptReason=""
         IF block.defDepStateIdle
            ASK block TO ChangeBlockState(Idle,block.activeStatus,"");
         ELSE
            ASK block TO ChangeBlockState(Running,block.activeStatus,"");
         END IF;
      END IF;
   ELSE
      IF ( (block.usesPM) AND 
           ( NOT( (block.pmMisDefer) AND (System.missionStatus=Mission) AND (activePhases>0)) ) )
         ASK block TO SetInterruptReason("OBPM");
         IF block.FailWait
            Interrupt(block,"Run");
         ELSIF block.ZeroWait
            ASK BlockTrigger[block.seqNum] TO Release;
         END IF;
      END IF;
   END IF;
END PROCEDURE;   {ExecuteGoToPMAction}


{ ExecuteInducedFailureAction - Executes the InducedFailure dependency action
  
  This procedure handles the InducedFailure action for a dependent block.
  In normal mode, it triggers a failure and sets returnFromMaint.
  In specialBackFlow mode, it restores the block based on defDepStateIdle.
  
  Parameters:
    IN block - The dependent block
}
PROCEDURE ExecuteInducedFailureAction(IN block : RBDBlockObj);
BEGIN
   IF specialBackFlow
      IF block.InterruptReason=""
         IF block.defDepStateIdle
            ASK block TO ChangeBlockState(Idle,block.activeStatus,"");
         ELSE
            ASK block TO ChangeBlockState(Running,block.activeStatus,"");
         END IF;
      END IF;
   ELSE
      ASK block TO SetInterruptReason("Induced_Failure");
      IF block.FailWait
         Interrupt(block,"Run");
      ELSIF block.ZeroWait
         ASK BlockTrigger[block.seqNum] TO Release;
      END IF;
      ASK block TO SetreturnFromMaint(TRUE);
   END IF;   
END PROCEDURE;   {ExecuteInducedFailureAction}


{ HandleReturnFromMaint - Handles blocks returning from maintenance
  
  This procedure handles the special case where a block is returning
  from maintenance and needs to restore its state based on the
  defDepStateIdle flag.
  
  Parameters:
    IN block - The block returning from maintenance
}
PROCEDURE HandleReturnFromMaint(IN block : RBDBlockObj);
BEGIN
   IF block.InterruptReason=""
      IF ((block.DepIdlePerc=100.0) OR (block.defDepStateIdle))  
         ASK block TO ChangeBlockState(Idle,block.activeStatus,"");
      ELSE  
         ASK block TO ChangeBlockState(Running,block.activeStatus,"");
      END IF;
      ASK block TO SetreturnFromMaint(FALSE);
   END IF;
END PROCEDURE;   {HandleReturnFromMaint}


{=================================================================================}
{                    FEV MODE DEPENDENCY HANDLING                                 }
{=================================================================================}

{ HandleFEVModeDependency - Handles dependency in FEV (Failure Event Vector) mode
  
  This procedure handles the special dependency logic when FEVmode is active.
  It updates the FevDepGroup, adjusts critFactor, and changes block state
  based on the dependency percentages.
  
  Parameters:
    IN block - The dependent block in FEV mode
}
PROCEDURE HandleFEVModeDependency(IN block : RBDBlockObj);
BEGIN
   IF block.DepNothingPerc<>100.0
      ASK block TO SetFevDepMode(TRUE); 
      IF NOT (FevDepGroup.Includes(block))
         ASK FevDepGroup TO Add(block);
      END IF;   
      IF ((System.Status=GGreen) OR (System.Status=YYellow))
         critFactor:=critFactor*(block.DepFailPerc+block.DepPMPerc+block.DepIdlePerc)/100.0;
      END IF;
   END IF;
   IF (block.DepFailPerc > 0.)
      ASK block TO ChangeBlockState(Repairing,block.activeStatus,"");
   ELSIF (block.DepPMPerc >0.) 
      ASK block TO ChangeBlockState(PM,block.activeStatus,"");
   ELSIF (block.DepIdlePerc>0.)
      ASK block TO ChangeBlockState(Idle,block.activeStatus,"");
   END IF;
END PROCEDURE;   {HandleFEVModeDependency}


{=================================================================================}
{                    BLOCK DEPENDENCY PROPAGATION                                 }
{=================================================================================}

{ PropagateBlockDependenciesDown - Propagates Down state to dependent blocks
  
  This procedure handles the propagation of a Down state change to all
  dependent blocks. It iterates through BlockDepGroup and applies the
  appropriate dependency action to each qualifying block.
  
  Parameters:
    IN sourceId - The ID of the source object that went Down
}
PROCEDURE PropagateBlockDependenciesDown(IN sourceId : INTEGER);
VAR
   tempBlock : RBDBlockObj;
   action    : STRING;
BEGIN
   FOREACH tempBlock IN BlockDepGroup 
      IF ((tempBlock.simDependencyNum=sourceId) AND (NOT tempBlock.IgnoreDep)) 
         IF ((tempBlock.opStatus=Running) OR (tempBlock.opStatus=Standby))
            IF (NOT FEVmode)
               IF (NOT tempBlock.returnFromMaint)                   
                  DetermineDependencyAction(tempBlock, action);
                  IF (action="GoIdle")
                     ExecuteGoIdleAction(tempBlock);
                  ELSIF (action="DoNothing")  
                     {do nothing}
                  ELSIF (action="GoToPM") 
                     ExecuteGoToPMAction(tempBlock);
                  ELSIF (action="InducedFailure")
                     ExecuteInducedFailureAction(tempBlock);
                  END IF;
               ELSE   
                  HandleReturnFromMaint(tempBlock);
               END IF;  {NOT tempBlock.returnFromMaint} 
            ELSE  {in FEVmode}
               HandleFEVModeDependency(tempBlock);
            END IF;
         END IF;
      END IF;
   END FOREACH;                            
END PROCEDURE;   {PropagateBlockDependenciesDown}


{ PropagateBlockDependenciesAllUp - Propagates AllUp state to dependent blocks
  
  This procedure handles the propagation of an AllUp state change to all
  dependent blocks. It restores blocks from Idle or Standby to Running.
  
  Parameters:
    IN sourceId - The ID of the source object that went AllUp
}
PROCEDURE PropagateBlockDependenciesAllUp(IN sourceId : INTEGER);
VAR
   tempBlock : RBDBlockObj;
BEGIN
   FOREACH tempBlock IN BlockDepGroup
      IF ((tempBlock.simDependencyNum=sourceId) AND (NOT tempBlock.IgnoreDep))  
         IF ((tempBlock.opStatus=Idle) OR (tempBlock.opStatus=Standby))   
            ASK tempBlock TO SetInterruptReason("Dependence_All_Up");
            ASK tempBlock TO ChangeBlockState(Running,tempBlock.activeStatus,"Dependence"); 
            IF tempBlock.FailWait
               Interrupt(tempBlock,"Run");
            ELSIF tempBlock.ZeroWait
               ASK BlockTrigger[tempBlock.seqNum] TO Release;
            END IF;
         END IF;
      END IF;
   END FOREACH; 
END PROCEDURE;   {PropagateBlockDependenciesAllUp}


{ PropagateBlockDependenciesStandby - Propagates NodeStandby state to dependent blocks
  
  This procedure handles the propagation of a NodeStandby state change to all
  dependent blocks. It puts Running or Idle blocks into Standby.
  
  Parameters:
    IN sourceId - The ID of the source object that went to Standby
}
PROCEDURE PropagateBlockDependenciesStandby(IN sourceId : INTEGER);
VAR
   tempBlock : RBDBlockObj;
BEGIN
   FOREACH tempBlock IN BlockDepGroup 
      IF ((tempBlock.simDependencyNum=sourceId) AND (NOT tempBlock.IgnoreDep))  
         IF ((tempBlock.opStatus=Running) OR (tempBlock.opStatus=Idle))
            ASK tempBlock TO SetInterruptReason("Dependence_Standby");
            ASK tempBlock TO ChangeBlockState(Standby,tempBlock.activeStatus,"Dependence"); 
            IF tempBlock.FailWait
               Interrupt(tempBlock,"Run");
            ELSIF tempBlock.ZeroWait
               ASK BlockTrigger[tempBlock.seqNum] TO Release;
            END IF;
         END IF;
      END IF;
   END FOREACH; 
END PROCEDURE;   {PropagateBlockDependenciesStandby}


{=================================================================================}
{                    NODE DEPENDENCY PROPAGATION                                  }
{=================================================================================}

{ PropagateNodeDependenciesDown - Propagates Down state to dependent nodes
  
  This procedure handles the propagation of a Down state change to all
  dependent nodes. It sets higherCold for cold standby nodes and
  recursively calls BackFlowDependencies.
  
  Parameters:
    IN sourceId - The ID of the source object that went Down
}
PROCEDURE PropagateNodeDependenciesDown(IN sourceId : INTEGER);
VAR
   tempNode : RBDNodeObj;
BEGIN
   FOREACH tempNode IN NodeDepGroup 
      IF ((tempNode.Status<>Down) AND (NOT tempNode.IgnoreDep))                
         IF (tempNode.simDependencyNum=sourceId)        
            IF (tempNode.coldStandby)                   
               ASK tempNode TO SetHigherCold(TRUE);
            END IF;
            ASK tempNode TO BackFlowDependencies(Down);
         END IF;
      END IF;
   END FOREACH; 
END PROCEDURE;   {PropagateNodeDependenciesDown}


{ PropagateNodeDependenciesAllUp - Propagates AllUp state to dependent nodes
  
  This procedure handles the propagation of an AllUp state change to all
  dependent nodes. It clears higherCold, recursively calls BackFlowDependencies,
  and runs cold logic for cold standby nodes.
  
  Parameters:
    IN sourceId - The ID of the source object that went AllUp
}
PROCEDURE PropagateNodeDependenciesAllUp(IN sourceId : INTEGER);
VAR
   tempNode : RBDNodeObj;
BEGIN
   FOREACH tempNode IN NodeDepGroup
      IF ((tempNode.Status<>Down) AND (NOT tempNode.IgnoreDep))                
         IF (tempNode.simDependencyNum=sourceId) 
            IF tempNode.higherCold
               ASK tempNode TO SetHigherCold(FALSE);
            END IF;
            ASK tempNode TO BackFlowDependencies(AllUp); 
            IF tempNode.coldStandby         
               ASK tempNode TO RunColdLogic;
            END IF;
         END IF;
      END IF;
   END FOREACH; 
END PROCEDURE;   {PropagateNodeDependenciesAllUp}


{ PropagateNodeDependenciesStandby - Propagates NodeStandby state to dependent nodes
  
  This procedure handles the propagation of a NodeStandby state change to all
  dependent nodes. It sets higherCold for cold standby nodes and
  recursively calls BackFlowDependencies.
  
  Parameters:
    IN sourceId - The ID of the source object that went to Standby
}
PROCEDURE PropagateNodeDependenciesStandby(IN sourceId : INTEGER);
VAR
   tempNode : RBDNodeObj;
BEGIN
   FOREACH tempNode IN NodeDepGroup 
      IF ((tempNode.Status<>Down) AND (NOT tempNode.IgnoreDep))                
         IF (tempNode.simDependencyNum=sourceId)  
            IF (tempNode.coldStandby)                   
               ASK tempNode TO SetHigherCold(TRUE);
            END IF;
            ASK tempNode TO BackFlowDependencies(NodeStandby);                      
         END IF;
      END IF;
   END FOREACH;   
END PROCEDURE;   {PropagateNodeDependenciesStandby}


{=================================================================================}
{                    BATCH RE-EVALUATION (ResendBackFlow)                         }
{=================================================================================}

{ ResendBlockBackFlow - Re-evaluates dependencies for all blocks with dependencies
  
  This procedure iterates through all blocks that have dependencies and
  re-sends the appropriate backflow based on their current state.
  Used during batch re-evaluation after cold standby processing.
}
PROCEDURE ResendBlockBackFlow;
VAR
   tempBlock : RBDBlockObj;
BEGIN
   FOREACH tempBlock IN blockHasDepsGroup
      IF tempBlock.activeStatus=Cut
         ASK tempBlock TO BackFlowDependencies(Down);
      ELSIF tempBlock.activeStatus=Active
         IF ((tempBlock.opStatus=Repairing) OR (tempBlock.opStatus=PM)  
             OR (tempBlock.opStatus=RepHold) OR (tempBlock.opStatus=PMhold))
            ASK tempBlock TO BackFlowDependencies(Down);
         END IF;
      END IF; 
   END FOREACH;
END PROCEDURE;   {ResendBlockBackFlow}


{ ResendEventBackFlow - Re-evaluates dependencies for all events with dependencies
  
  This procedure iterates through all events that have dependencies and
  re-sends the appropriate backflow based on their current state.
  Used during batch re-evaluation after cold standby processing.
}
PROCEDURE ResendEventBackFlow;
VAR
   tempEvent : RBDEventObj;
BEGIN
   FOREACH tempEvent IN eventHasDepsGroup
      IF tempEvent.activeStatus=Cut
         ASK tempEvent TO BackFlowDependencies(Down);      
      ELSIF tempEvent.activeStatus=Active   
         IF (tempEvent.opStatus=Failure)
            ASK tempEvent TO BackFlowDependencies(Down);
         END IF;
      END IF;
   END FOREACH;
END PROCEDURE;   {ResendEventBackFlow}


{ ResendNodeBackFlow - Re-evaluates dependencies for all nodes with dependencies
  
  This procedure iterates through all nodes that have dependencies and
  re-sends the appropriate backflow based on their current state.
  Used during batch re-evaluation after cold standby processing.
}
PROCEDURE ResendNodeBackFlow;
VAR
   tempNode : RBDNodeObj;
BEGIN
   FOREACH tempNode IN nodeHasDepsGroup
      IF (tempNode.Status=Down)
         ASK tempNode TO BackFlowDependencies(Down);
      END IF;
   END FOREACH;
END PROCEDURE;   {ResendNodeBackFlow}


{ ExecuteResendBackFlow - Main entry point for batch dependency re-evaluation
  
  This procedure is the main entry point for the ResendBackFlow operation.
  It sets the specialBackFlow flag, re-evaluates all dependencies, and
  then clears the flag. This is called after cold standby processing
  to ensure all dependencies are properly synchronized.
}
PROCEDURE ExecuteResendBackFlow;
BEGIN
   specialBackFlow:=TRUE;
   ResendBlockBackFlow;
   ResendEventBackFlow;
   ResendNodeBackFlow;
   specialBackFlow:=FALSE;
END PROCEDURE;   {ExecuteResendBackFlow}


{=================================================================================}
{                    MAIN BACKFLOW ENTRY POINTS                                   }
{=================================================================================}

{ ProcessBackFlowDependencies - Main entry point for dependency propagation
  
  This procedure is the main entry point for processing backward dependency
  propagation. It dispatches to the appropriate propagation procedures
  based on the change type.
  
  Parameters:
    IN sourceId   - The ID of the source object
    IN changeType - The type of state change (Down, AllUp, NodeStandby)
    IN hasDepObjects - Whether the source has dependent objects
}
PROCEDURE ProcessBackFlowDependencies(IN sourceId : INTEGER;
                                      IN changeType : NodeStatusType;
                                      IN hasDepObjects : BOOLEAN);
BEGIN
   IF hasDepObjects    
      IF changeType=Down
         PropagateBlockDependenciesDown(sourceId);
         PropagateNodeDependenciesDown(sourceId);
      ELSIF changeType=AllUp
         PropagateBlockDependenciesAllUp(sourceId);
         PropagateNodeDependenciesAllUp(sourceId);
      ELSIF changeType=NodeStandby
         PropagateBlockDependenciesStandby(sourceId);
         PropagateNodeDependenciesStandby(sourceId);
      END IF;
   END IF;
END PROCEDURE;   {ProcessBackFlowDependencies}


{ ShouldTriggerBackFlow - Determines if backflow should be triggered
  
  This procedure determines whether a state change should trigger
  backward dependency propagation based on the simulation state
  and the nature of the state change.
  
  Parameters:
    IN simInProgress   - Whether simulation is in progress
    IN hasDepObjects   - Whether the object has dependent objects
    IN priorStatus     - Previous status
    IN newStatus       - New status
    IN coldStandby     - Whether the object is in cold standby mode
    IN higherCold      - Whether a parent is in cold standby
  
  Returns:
    TRUE if backflow should be triggered, FALSE otherwise
}
PROCEDURE ShouldTriggerBackFlow(IN simInProgress, hasDepObjects : BOOLEAN;
                                IN priorStatus, newStatus : NodeStatusType;
                                IN coldStandby, higherCold : BOOLEAN) : BOOLEAN;
BEGIN
   IF ((simInProgress) AND (hasDepObjects) AND (priorStatus<>newStatus) AND (NOT coldStandby))
      RETURN TRUE;
   ELSE
      RETURN FALSE;
   END IF;
END PROCEDURE;   {ShouldTriggerBackFlow}


{ DetermineBackFlowChangeType - Determines the change type for backflow
  
  This procedure determines what type of backflow change should be
  propagated based on the prior and new status values.
  
  Parameters:
    IN  priorStatus - Previous status
    IN  newStatus   - New status
    IN  higherCold  - Whether a parent is in cold standby
    OUT changeType  - The determined change type for backflow
    OUT shouldPropagate - Whether backflow should be propagated
}
PROCEDURE DetermineBackFlowChangeType(IN priorStatus, newStatus : NodeStatusType;
                                      IN higherCold : BOOLEAN;
                                      OUT changeType : NodeStatusType;
                                      OUT shouldPropagate : BOOLEAN);
BEGIN
   shouldPropagate := FALSE;
   changeType := AllUp;  {default}
   
   IF ((priorStatus=Down) OR (priorStatus=NodePM)) 
      IF ((newStatus=NodeStandby) OR (higherCold))
         changeType := NodeStandby;
         shouldPropagate := TRUE;
      ELSIF ((newStatus=AllUp) OR (newStatus=Degraded) OR (newStatus=NodeIdle))
         changeType := AllUp;
         shouldPropagate := TRUE;
      END IF;
   ELSIF ((newStatus=Down) OR (newStatus=NodePM))
      changeType := Down;
      shouldPropagate := TRUE;
   END IF;
END PROCEDURE;   {DetermineBackFlowChangeType}
