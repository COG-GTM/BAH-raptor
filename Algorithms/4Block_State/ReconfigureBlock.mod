{++++++++++++++++++++++++++++++++++++++RAPTOR++++++++++++++++++++++++++++++++++++++}
{+                                                                                +}
{+  SimulationEngine Integration: Reconfigurer.mod                                +}
{+                                                                                +}
{+  This method's core algorithms have been extracted and organized into          +}
{+  SimulationEngine/Reconfigurer.mod for modular reuse. The extracted            +}
{+  procedures include:                                                           +}
{+    - DetermineBlockBackFlowType: Backflow type determination                   +}
{+    - ExecuteReconfigureBlock: Main entry point for block reconfiguration       +}
{+    - ExecuteReconfigureSystem: System reconfiguration for path changes         +}
{+                                                                                +}
{+  This file retains the original implementation for backward compatibility.     +}
{+  New code should consider using the modular procedures from Reconfigurer.mod.  +}
{+                                                                                +}
{++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++}

   ASK METHOD ReconfigureBlock(IN RunChange,FailChange,IdleChange,StandbyChange,pmChange: INTEGER);  
    VAR
        tempBlock                                 : RBDBlockObj;
        tempNode                                  : RBDNodeObj;
    BEGIN
    IF ((hasDepObjects) AND (simInProgress))
       IF    ((FailChange=1) OR (pmChange=1))  {block just failed or was cut}
                  BackFlowDependencies(Down);
       ELSIF (StandbyChange=1)
                  BackFlowDependencies(NodeStandby);
       ELSIF ((RunChange=1) AND ((FailChange=-1) OR (StandbyChange=-1) OR (pmChange=-1)))
                  BackFlowDependencies(AllUp);
       ELSIF ((IdleChange=1) AND ((FailChange=-1) OR (StandbyChange=-1) OR (pmChange=1)))
                  BackFlowDependencies(AllUp);
       END IF;
    END IF;
    tempNode := ASK window Descendant("RBDNode", EFPAnode);                       
    ASK tempNode TO ReconfigureNode(RunChange,FailChange,IdleChange,StandbyChange,pmChange,EFPAlink);  
   END METHOD;                      
     
    ASK METHOD ReconfigureSystem(IN inPath: INTEGER);
     VAR
        tempnode                      : RBDNodeObj;
     BEGIN
        NumActivePaths:=NumActivePaths-1; 
        tempnode := ASK window Descendant("RBDNode", EFPAnode);              
        ASK tempnode TO ReconfigureSystem(EFPAlink);        
  END METHOD;      {ReconfigureSystem}          

