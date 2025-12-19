# RAPTOR 7.0 Python Migration Project Plan

## Executive Summary

This document outlines a comprehensive, phased approach to migrating the RAPTOR 7.0 Reliability Block Diagram (RBD) simulation software from Modula-2 to Python. The migration prioritizes the core simulation engine first, followed by data models, algorithms, and finally the user interface. The plan emphasizes maintaining behavioral correctness through golden-master testing, achieving high code coverage, and establishing a clean architectural separation between the simulation engine and UI components.

**Estimated Total Duration:** 18-24 months  
**Estimated Total Effort:** 8-12 FTEs

---

## 1. Current Architecture Analysis

### 1.1 Codebase Overview

The RAPTOR 7.0 codebase consists of approximately 30,000+ lines of Modula-2 code organized into the following major components:

| Module | Lines | Description | Migration Priority |
|--------|-------|-------------|-------------------|
| IRunsim.mod | 9,258 | Core simulation engine, discrete event simulation | Phase 1 (Highest) |
| DRunsim.mod | 146 | Simulation data definitions and types | Phase 1 |
| DObjects.mod | 557 | Core object model definitions | Phase 1 |
| IObjects.mod | ~2,000 | Object implementations | Phase 2 |
| Algorithms/ | ~2,500 | State management and propagation algorithms | Phase 2 |
| IDisplay.mod | 10,399 | UI rendering and window management | Phase 4 |
| IMenubar.mod | 5,066 | Menu handling and user interaction | Phase 4 |
| IFileFx.mod | ~1,500 | File I/O operations | Phase 3 |
| IAnalyze.mod | ~2,000 | Analysis and reporting | Phase 3 |
| Other modules | ~5,000 | Supporting functionality | Phase 3-4 |

### 1.2 Key Technical Characteristics

**Discrete Event Simulation Framework:**
- Custom simulation control via SimMod (StartSimulation, StopSimulation, Interrupt, TriggerObj)
- Activity groups and monitored statistics (ITimedStatObj, RStatObj, IStatObj)
- Multiple random number streams with antithetic variate support
- Time-based event scheduling with priority handling

**Object Model Hierarchy:**
```
RBDBasicObj (ImageObj)
    |-- RBDNodeObj (6 status types: AllUp, Degraded, Down, NodeIdle, NodeStandby, NodePM)
    |-- RBDBlockObj (8 status types: Running, Repairing, RepHold, PM, PMhold, Idle, Standby, Done)
    |-- RBDEventObj (3 status types: Armed, Success, Failure)
    |-- RBDHierObj (Hierarchical containers)
LinkObj (PolygonObj) - 6 status types
```

**Algorithm Subsystems:**
1. Node Status Management (ChangeNodeState, ReconfigureNode)
2. Dependency Propagation (BackFlowDependencies, ResendBackFlow)
3. Simulation Initialization (RunEFPA, SetToInitValues, StartEngine)
4. Block State Management (ChangeBlockState, ReconfigureBlock)
5. Hierarchy Status (ChangeStatus, ChangeDSIStatus)
6. Event State Management (ChangeEventState, ReconfigureEvent, ConductEvent)

**Tight Coupling Issues:**
- Simulation logic directly calls UI rendering (GraphicsOutput flag checks)
- State change methods include both business logic and visual updates
- Cost/statistics tracking interleaved with state transitions

---

## 2. Migration Strategy

### 2.1 Architectural Principles

The Python implementation will follow a clean separation of concerns:

```
+------------------+     +------------------+     +------------------+
|   Domain Model   |     | Simulation Engine|     |    UI Layer      |
|  (Pure Python)   |<--->|   (Headless)     |---->|  (PyQt/Web)      |
+------------------+     +------------------+     +------------------+
        |                        |                        |
        v                        v                        v
+------------------+     +------------------+     +------------------+
|  Data Classes    |     |  Event Bus       |     |  Event Handlers  |
|  State Machines  |     |  RNG Streams     |     |  Rendering       |
|  Validation      |     |  Statistics      |     |  User Input      |
+------------------+     +------------------+     +------------------+
```

**Key Architectural Decisions:**

1. **Event-Driven Decoupling:** Replace direct UI calls with typed event emission. The simulation engine emits events (StateChanged, CostUpdated, LogEntry, Progress) that UI components subscribe to.

2. **Headless Engine First:** The simulation engine must be fully functional and testable without any UI dependencies.

3. **RNG Parity:** Implement exact random number stream semantics matching the original (stream IDs, seeding via FetchRaptorSeed equivalent, antithetic mode for negative stream IDs).

4. **Golden-Master Testing:** Use legacy RAPTOR outputs as the correctness oracle for all migrated components.

### 2.2 Technology Stack Recommendations

| Component | Recommended Technology | Rationale |
|-----------|----------------------|-----------|
| **Simulation Engine** | Custom DES kernel (heapq-based) | Matches SimMod semantics (triggers, interrupts, activity groups) better than SimPy's generator-based approach |
| **Statistics** | NumPy + custom monitors | Replicate ITimedStatObj, RStatObj, IStatObj behavior |
| **Data Classes** | Python dataclasses + Pydantic | Type safety, validation, serialization |
| **GUI Framework** | PyQt6 / PySide6 | QGraphicsScene/QGraphicsView maps well to RBD canvas; rich widget library for dialogs |
| **Testing** | pytest + Hypothesis | Unit tests, property-based testing for state machines |
| **Coverage** | pytest-cov | Track coverage metrics per phase |
| **File I/O** | Standard library + custom parsers | Maintain .rbd file format compatibility |
| **Logging** | Python logging + structured events | Replace WriteEvents functionality |

---

## 3. Phase Breakdown

### Phase 1: Foundation and Core Engine (Months 1-6)

**Objective:** Establish project infrastructure, migrate core data models, and implement the headless discrete event simulation engine.

#### 3.1.1 Deliverables

1. **Project Infrastructure**
   - Python project structure (src/, tests/, docs/)
   - CI/CD pipeline with automated testing
   - Development environment setup (pyproject.toml, pre-commit hooks)
   - Golden-master test harness framework

2. **Core Data Models** (from DObjects.mod, DRunsim.mod)
   - Enumeration types: NodeStatusType, BlockStatusType, EventStatusType, LinkStatusType, ActiveStatusType, SparingType
   - Base classes: RBDBasicObj, SimBasicObj
   - Entity classes: RBDNodeObj, RBDBlockObj, RBDEventObj, RBDHierObj, LinkObj
   - Supporting types: SparePoolObj, PhaseObj, RapTriggerObj

3. **Discrete Event Simulation Kernel**
   - Event queue (priority queue with time-based ordering)
   - Simulation clock and time advancement
   - TriggerObj equivalent for scheduled events
   - Interrupt mechanism for preemption
   - Activity groups for concurrent activities
   - SimControlObj equivalent for simulation control

4. **Random Number Generation**
   - Stream management (11 system streams + per-block streams)
   - Seeding function (FetchRaptorSeed equivalent)
   - Antithetic variate support (negative stream IDs)
   - Distribution implementations matching original

5. **Statistical Monitoring**
   - ITimedStatObj equivalent (time-weighted statistics)
   - RStatObj equivalent (running statistics)
   - IStatObj equivalent (integer statistics)
   - LMONITORED variable support

#### 3.1.2 Testing Strategy

**Unit Tests:**
- Each data class: constructor, property access, serialization
- Each enumeration: all values, transitions
- Event queue: ordering, insertion, removal, peek
- RNG streams: seeding, sequence generation, antithetic mode
- Statistical monitors: accumulation, reset, reporting

**Integration Tests:**
- Simple simulation scenarios (single block, single node)
- Time advancement with multiple scheduled events
- Interrupt handling and event cancellation

**Golden-Master Tests:**
- Define 5-10 canonical input models
- Capture baseline outputs from legacy RAPTOR (if available)
- Compare Python outputs with tolerances for floating-point

**Coverage Targets:**
| Component | Line Coverage | Branch Coverage |
|-----------|--------------|-----------------|
| Data Models | 90% | 85% |
| DES Kernel | 85% | 80% |
| RNG Streams | 95% | 90% |
| Statistics | 90% | 85% |

**Estimated Effort:** 3-4 FTEs for 6 months

---

### Phase 2: Core Algorithms (Months 7-12)

**Objective:** Migrate all state management and propagation algorithms from the Algorithms/ directory.

#### 3.2.1 Deliverables

1. **Node Status Management** (from Algorithms/1Node_Status/)
   - ChangeNodeState method with full state transition logic
   - ReconfigureNode method for link aggregation
   - Path counter management (pathFailValue, pathIdleValue, pathStandbyValue, pathPMValue)
   - Cold standby logic (RunColdLogic, ColdChangeGroup)

2. **Dependency Propagation** (from Algorithms/2Dependency/)
   - BackFlowDependencies method for upstream propagation
   - ResendBackFlow for batch re-evaluation
   - Dependency action handling (GoIdle, DoNothing, GoToPM, InducedFailure)
   - Probability-based action selection

3. **Simulation Initialization** (from Algorithms/3Kickoff_to_Sim/)
   - RunEFPA procedure (multi-phase initialization)
   - NRBD calculation (Node Reliability Block Diagram)
   - TestFail method for EFPA value determination
   - SetToInitValues for block/node initialization
   - StartEngine procedure (full simulation setup)
   - ValidateRBD for model validation

4. **Block State Management** (from Algorithms/4Block_State/)
   - ChangeBlockState method with cost/time tracking
   - ReconfigureBlock for downstream propagation
   - Spare management integration
   - PM (Preventive Maintenance) handling

5. **Hierarchy Status** (from Algorithms/5Hierarchy_Status/)
   - ChangeStatus for hierarchical containers
   - ChangeDSIStatus for downstream indicator updates
   - IncNumFailed/DecNumFailed counters

6. **Event State Management** (from Algorithms/6Event_State/)
   - ChangeEventState method
   - ReconfigureEvent for event propagation
   - ConductEvent for event execution

7. **System Analysis**
   - AnalyzeSystem procedure
   - CheckColds for cold standby verification
   - Capacity analysis (DetermineMaxCapacity, FlowingAtMaxCap)

#### 3.2.2 Testing Strategy

**Unit Tests:**
- Each state transition: pre-state, action, post-state assertions
- Path counter arithmetic: increment, decrement, aggregation
- Dependency action selection: deterministic (100%) and probabilistic cases
- EFPA/NRBD calculations: known graph topologies

**Property-Based Tests (Hypothesis):**
- State machine invariants: no negative counters, valid state combinations
- GoodPathsRequired constraints: node status matches path counts
- Link status priority ordering: fail > PM > idle > standby > up
- Dependency propagation termination: no infinite loops
- Idempotency: repeated calls with same input produce same output

**Integration Tests:**
- Small graph scenarios (3-5 nodes, 5-10 blocks)
- Cascading failures through dependency chains
- Cold standby activation sequences
- Phase change propagation

**Golden-Master Tests:**
- Medium complexity models (10-20 nodes)
- Compare state sequences and timing
- Validate cost accumulation
- Check event logs match

**Coverage Targets:**
| Component | Line Coverage | Branch Coverage |
|-----------|--------------|-----------------|
| Node State | 90% | 85% |
| Block State | 90% | 85% |
| Dependency | 85% | 80% |
| EFPA/NRBD | 85% | 75% |
| Hierarchy | 85% | 80% |
| Event State | 85% | 80% |

**Estimated Effort:** 3-4 FTEs for 6 months

---

### Phase 3: Simulation Runtime and I/O (Months 13-18)

**Objective:** Complete the simulation runtime, implement file I/O, and add analysis/reporting capabilities.

#### 3.3.1 Deliverables

1. **Full Simulation Runtime** (from IRunsim.mod)
   - StartEngine complete implementation
   - Run/Repair/PerformPM block activities
   - Spare pool management (PoolObj, CustomSpares)
   - Resource management integration
   - Phase change handling (ControlPhaseChanges, ConductPhaseChange)
   - Statistics collection and reporting
   - End simulation handling (EndSimulation, CallEndSimulation)

2. **Output Generation**
   - Event logging (WriteEvents equivalent)
   - Cost results (ProduceCostResults)
   - Availability plots (GenerateAoPlotData)
   - Key parameter files
   - End-of-run summaries
   - FMECA array generation

3. **File I/O** (from IFileFx.mod)
   - .rbd file format parser (read)
   - .rbd file format writer (save)
   - Library file handling
   - Configuration file management
   - Export formats (CSV, reports)

4. **Analysis Module** (from IAnalyze.mod)
   - BlockAlphaSort, NodeAlphaSort, EventAlphaSort
   - CreateDomainTree
   - RandomGenObj implementations (all 22 distributions)
   - Reliability calculations

5. **FEV Mode** (Failure Effects Visualization)
   - StartFEVmode, EndFEVmode
   - RefreshAllFEV, RefreshPhase
   - FEV-specific state handling

#### 3.3.2 Testing Strategy

**Unit Tests:**
- Each distribution: parameter validation, sample generation, moments
- File parsing: valid files, malformed files, edge cases
- Output formatting: numeric precision, string formatting
- Spare pool operations: allocation, deallocation, ordering

**Integration Tests:**
- Complete simulation runs (start to end)
- Multi-run scenarios with statistics aggregation
- Phase transitions during simulation
- Spare exhaustion scenarios

**End-to-End Tests:**
- Load model, run simulation, verify outputs
- Round-trip file I/O (load, save, reload, compare)
- FEV mode activation and visualization data

**Golden-Master Tests:**
- Full simulation runs on complex models
- Compare all output files (event logs, cost reports, availability data)
- Verify statistical summaries within tolerance

**Coverage Targets:**
| Component | Line Coverage | Branch Coverage |
|-----------|--------------|-----------------|
| Runtime | 85% | 75% |
| File I/O | 90% | 85% |
| Analysis | 85% | 80% |
| Outputs | 85% | 80% |
| FEV Mode | 80% | 70% |

**Estimated Effort:** 2-3 FTEs for 6 months

---

### Phase 4: User Interface (Months 19-24)

**Objective:** Implement the complete graphical user interface using PyQt6/PySide6.

#### 3.4.1 Deliverables

1. **Main Window and Framework**
   - Application window with menu bar, toolbars, status bar
   - Multiple document interface (MDI) or tabbed interface
   - Workspace/simulation/analysis view switching
   - Zoom and pan controls

2. **RBD Canvas** (replacing IDisplay.mod functionality)
   - QGraphicsScene-based canvas
   - Node rendering (all 5 types with status colors)
   - Block rendering (with inner square for active status)
   - Event rendering
   - Link rendering with arrowheads
   - Hierarchy container rendering
   - Selection handling (single, multi, box select)
   - Drag and drop for element placement
   - Link creation with rubber-band preview

3. **Property Dialogs**
   - Block properties (failure/repair distributions, costs, sparing)
   - Node properties (k-of-n, phases, dependencies)
   - Event properties
   - Hierarchy properties
   - System properties
   - Spare pool configuration
   - Resource pool configuration
   - Phase definition

4. **Menu System** (replacing IMenubar.mod)
   - File menu (New, Open, Save, Export, Print)
   - Edit menu (Cut, Copy, Paste, Delete, Select All)
   - View menu (Zoom, Grid, Toolbars)
   - Simulation menu (Run, Pause, Step, Stop)
   - Analysis menu (Results, Reports, Graphs)
   - Help menu

5. **Simulation Controls**
   - Simulation toolbar (play, pause, step, stop)
   - Speed control
   - Progress display
   - Real-time status updates via event subscription

6. **Results and Visualization**
   - Availability graphs (time series)
   - Cost breakdown charts
   - Results tables
   - Export to various formats

7. **Event Bus Integration**
   - Subscribe to simulation events
   - Update canvas colors based on state changes
   - Display progress and status
   - Handle user interrupts

#### 3.4.2 Testing Strategy

**Unit Tests:**
- Menu command routing
- Dialog validation logic
- File open/save parsing
- Canvas coordinate transformations
- Selection logic

**Widget Tests (pytest-qt):**
- Dialog open/close/accept/cancel
- Property editing and validation
- Menu item enable/disable states
- Toolbar button states

**Integration Tests:**
- Create model via UI, save, reload
- Run simulation with visual updates
- Export results in various formats

**End-to-End Tests:**
- Complete workflow: create model, configure, simulate, analyze
- Comparison with legacy UI behavior (manual verification)

**Coverage Targets:**
| Component | Line Coverage | Branch Coverage |
|-----------|--------------|-----------------|
| Main Window | 75% | 65% |
| Canvas | 80% | 70% |
| Dialogs | 80% | 75% |
| Menus | 85% | 80% |
| Results | 80% | 75% |

**Note:** UI coverage targets are lower because visual rendering code is difficult to unit test. Focus on logic coverage and supplement with manual/automated UI testing.

**Estimated Effort:** 2-3 FTEs for 6 months

---

## 4. Testing Strategy Summary

### 4.1 Test Pyramid

```
                    /\
                   /  \
                  / E2E \        <- Golden-master, full workflow
                 /--------\
                /Integration\    <- Component interactions
               /--------------\
              /   Unit Tests   \ <- Individual functions/classes
             /------------------\
```

### 4.2 Golden-Master Testing Framework

The golden-master approach is critical for ensuring behavioral parity:

1. **Baseline Capture:**
   - Run legacy RAPTOR on canonical test models
   - Capture all outputs: event logs, cost files, availability data, statistics
   - Version control these baselines as test fixtures

2. **Comparison Engine:**
   - Parse both legacy and Python outputs
   - Apply tolerances for floating-point comparisons (1e-6 relative, 1e-10 absolute)
   - Report differences with context

3. **Test Model Suite:**
   - Simple: Single block, single node (sanity check)
   - Basic: Series/parallel configurations (3-5 nodes)
   - Medium: K-of-N redundancy, dependencies (10-20 nodes)
   - Complex: Hierarchies, phases, cold standby (50+ nodes)
   - Edge cases: Loops, capacity constraints, spare exhaustion

### 4.3 Property-Based Testing

Use Hypothesis for state machine testing:

```python
from hypothesis import given, strategies as st

@given(st.lists(st.sampled_from(list(NodeStatusType)), min_size=1, max_size=100))
def test_node_state_transitions_maintain_invariants(transitions):
    node = create_test_node()
    for new_status in transitions:
        node.change_state(new_status)
        assert node.num_good_paths >= 0
        assert node.status in NodeStatusType
        # ... other invariants
```

### 4.4 Coverage Requirements by Phase

| Phase | Overall Line | Overall Branch | Critical Path Line |
|-------|-------------|----------------|-------------------|
| Phase 1 | 85% | 80% | 90% |
| Phase 2 | 85% | 80% | 90% |
| Phase 3 | 85% | 75% | 85% |
| Phase 4 | 75% | 65% | 80% |
| **Final** | **80%** | **75%** | **85%** |

"Critical Path" refers to core simulation logic, state machines, and algorithms.

### 4.5 Continuous Integration

- Run unit tests on every commit
- Run integration tests on every PR
- Run golden-master tests nightly
- Coverage gates: PRs must not decrease coverage
- Performance benchmarks: Track simulation time for standard models

---

## 5. Risk Mitigation

### 5.1 Technical Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| RNG parity failure | High | High | Early prototype of RNG system; dedicated test suite for stream behavior |
| Performance regression | Medium | Medium | Profile early; identify hotspots; consider PyPy/Cython for critical paths |
| State machine bugs | Medium | High | Property-based testing; exhaustive transition testing |
| File format incompatibility | Medium | Medium | Comprehensive parser tests; round-trip validation |
| UI feature parity | Medium | Medium | Detailed feature inventory; prioritize critical workflows |
| Dependency propagation errors | Medium | High | Small graph tests with known outcomes; visual debugging tools |

### 5.2 Process Risks

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Legacy binary unavailable | Medium | High | Capture baselines early; document expected behavior |
| Incomplete documentation | High | Medium | Reverse-engineer from code; create documentation as we go |
| Scope creep | Medium | Medium | Strict phase boundaries; change control process |
| Knowledge silos | Medium | Medium | Pair programming; code reviews; documentation |

### 5.3 RNG Parity Deep Dive

The original code uses multiple random streams with specific semantics:

```modula2
NEW(SysStream,1..11);
FOR i:=1 TO 11
   NEW(SysStream[i]);
   ASK SysStream[i] TO SetSeed(FetchRaptorSeed(ABS(sysStreams[i])));
   IF sysStreams[i]<0
      ASK SysStream[i] TO SetAntithetic(TRUE);
   END IF;   
END FOR;
```

**Mitigation Steps:**
1. Document FetchRaptorSeed algorithm exactly
2. Implement identical seeding in Python
3. Create test that generates 10,000 values from each stream and compares
4. Test antithetic mode produces expected negation
5. Verify stream independence (no cross-contamination)

---

## 6. Recommended Python Libraries

### 6.1 Core Dependencies

```toml
[project]
dependencies = [
    "numpy>=1.24.0",           # Numerical operations, statistics
    "pydantic>=2.0.0",         # Data validation and settings
    "PyQt6>=6.5.0",            # GUI framework (or PySide6)
    "pytest>=7.0.0",           # Testing framework
    "pytest-cov>=4.0.0",       # Coverage reporting
    "hypothesis>=6.0.0",       # Property-based testing
    "pytest-qt>=4.0.0",        # Qt testing utilities
]
```

### 6.2 Optional/Development Dependencies

```toml
[project.optional-dependencies]
dev = [
    "black",                   # Code formatting
    "ruff",                    # Linting
    "mypy",                    # Type checking
    "pre-commit",              # Git hooks
    "sphinx",                  # Documentation
]
perf = [
    "cython",                  # Performance optimization
    "line-profiler",           # Profiling
]
```

### 6.3 Library Mapping

| Modula-2 Module | Python Equivalent |
|-----------------|-------------------|
| SimMod | Custom DES kernel (heapq + dataclasses) |
| StatMod | NumPy + custom monitor classes |
| GrpMod (QueueObj) | collections.deque or list |
| IOMod (StreamObj) | Python file I/O + pathlib |
| MathMod | math + numpy |
| GTypes | Enum classes + dataclasses |
| OSMod | os, pathlib, subprocess |
| UtilMod | datetime, time |

---

## 7. Project Timeline

```
Month:  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24
        |------ Phase 1 ------|------ Phase 2 ------|--- Phase 3 ---|--- Phase 4 ---|
        
Phase 1: Foundation & Core Engine
        [Infrastructure  ][Data Models][DES Kernel ][RNG/Stats  ]
        
Phase 2: Core Algorithms  
        [Node State][Block State][Dependency ][EFPA/Init  ][Hierarchy/Event]
        
Phase 3: Runtime & I/O
        [Full Runtime    ][File I/O   ][Analysis   ][FEV Mode]
        
Phase 4: User Interface
        [Main Window][Canvas     ][Dialogs    ][Integration]
```

### 7.1 Milestones

| Milestone | Target Date | Criteria |
|-----------|-------------|----------|
| M1: Infrastructure Complete | Month 2 | CI/CD running, project structure, golden-master harness |
| M2: Headless Engine Alpha | Month 6 | Simple simulations run correctly, 85% coverage |
| M3: Algorithm Migration Complete | Month 12 | All algorithms ported, golden-master tests pass |
| M4: Full Simulation Beta | Month 18 | Complete simulation capability, file I/O working |
| M5: UI Alpha | Month 21 | Basic UI functional, can create and run models |
| M6: Release Candidate | Month 24 | Feature complete, all tests passing, documentation |

---

## 8. Team Structure Recommendation

### 8.1 Core Team

- **Technical Lead** (1): Architecture decisions, code reviews, risk management
- **Simulation Engineers** (2-3): DES kernel, algorithms, runtime
- **Python Developers** (2-3): Data models, file I/O, utilities
- **UI Developer** (1-2): PyQt implementation, canvas, dialogs
- **QA Engineer** (1): Test strategy, golden-master framework, coverage

### 8.2 Skills Required

- Strong Python (3.10+) experience
- Understanding of discrete event simulation
- Experience with PyQt/PySide (for UI phase)
- Familiarity with Modula-2 or similar languages (helpful)
- Testing expertise (pytest, property-based testing)

---

## 9. Success Criteria

### 9.1 Functional Requirements

1. **Behavioral Parity:** Python simulation produces identical results to legacy RAPTOR for all test models (within floating-point tolerance)
2. **File Compatibility:** Can read and write .rbd files compatible with legacy format
3. **Feature Completeness:** All simulation modes (standard, FEV, phased) supported
4. **UI Equivalence:** All critical workflows achievable through new UI

### 9.2 Quality Requirements

1. **Code Coverage:** Minimum 80% line coverage, 75% branch coverage
2. **Test Suite:** Comprehensive unit, integration, and golden-master tests
3. **Documentation:** API documentation, user guide, developer guide
4. **Performance:** Simulation time within 2x of legacy for typical models

### 9.3 Acceptance Testing

Final acceptance requires:
1. All golden-master tests passing
2. Coverage targets met
3. Performance benchmarks acceptable
4. User acceptance testing with domain experts
5. Documentation review complete

---

## 10. Appendix: Module Dependency Graph

```
MRaptor7.mod (Main Entry)
    |
    +-- Display (IDisplay.mod)
    |       +-- Objects, Runsim, Analyze, FileFx, Intract, Menubar
    |
    +-- Menubar (IMenubar.mod)
            +-- Display, Objects, Runsim, FileFx, Intract, Print

IRunsim.mod (Simulation Engine)
    +-- SimMod, StatMod, IOMod, GrpMod
    +-- Display (for GraphicsOutput)
    +-- Objects (RBDBlockObj, RBDNodeObj, etc.)
    +-- Analyze (RandomGenObj, sorting)
    +-- Intract (alerts)

DObjects.mod (Data Definitions)
    +-- Image, GTypes, Fill, Intract, GrpMod, SimMod, Analyze

Algorithms/
    +-- All depend on Objects, Runsim, Display (for GraphicsOutput)
```

---

## 11. Appendix: State Transition Diagrams

### Node Status Transitions

```
                    +--------+
                    | AllUp  |<---------+
                    +--------+          |
                       |  ^             |
            fail/PM    |  | repair      |
                       v  |             |
                    +--------+          |
         +--------->|Degraded|----------+
         |          +--------+          |
         |             |                |
         |    more     |  all paths     |
         |    paths    |  fail          |
         |    fail     v                |
         |          +--------+          |
         +----------|  Down  |----------+
                    +--------+
                       ^  |
                       |  | (also NodeIdle, NodeStandby, NodePM)
                       +--+
```

### Block Status Transitions

```
+----------+     fail      +----------+
| Running  |-------------->| Repairing|
+----------+               +----------+
     ^                          |
     |        repair            |
     +--------------------------+
     |                          |
     |  +----------+            |
     +--| Standby  |<-----------+ (cold standby)
     |  +----------+            |
     |                          |
     |  +----------+            |
     +--|   Idle   |<-----------+ (dependency)
     |  +----------+            |
     |                          |
     |  +----------+            |
     +--|    PM    |<-----------+ (scheduled)
        +----------+
```

---

## 12. Appendix: Glossary

| Term | Definition |
|------|------------|
| RBD | Reliability Block Diagram - graphical representation of system reliability |
| EFPA | Effective Flow Path Analysis - algorithm to determine operational paths |
| NRBD | Node Reliability Block Diagram - connectivity analysis for reliability |
| DES | Discrete Event Simulation - simulation paradigm based on event scheduling |
| FEV | Failure Effects Visualization - mode showing failure impact |
| PM | Preventive Maintenance - scheduled maintenance activities |
| Cold Standby | Backup components that are inactive until needed |
| Golden Master | Reference outputs from legacy system used for comparison testing |

---

*Document Version: 1.0*  
*Created: December 2024*  
*Author: Migration Planning Team*
