"""
RAPTOR Enumerations and Type Definitions

Extracted from DObjects.mod - Modula-2 Definition Module
Original Authors: Chuck Carter / Steve Brown / Tony Malerich

These enumerations define the core status types and operational states
used throughout the RAPTOR reliability simulation framework.
"""

from enum import Enum, IntEnum, auto


class DirectionType(Enum):
    """Direction of connection flow in the RBD graph.

    Used to indicate the direction of links between nodes and blocks.
    Source: DObjects.mod line 20
    """
    INTO = auto()
    OUTOF = auto()
    MINUS_INTO = auto()
    MINUS_OUTOF = auto()


class BlockStatusType(Enum):
    """Operational status of an RBD Block.

    Represents the current operational state of a block component.
    Source: DObjects.mod line 25

    States:
        Running: Block is operating normally
        Repairing: Block is undergoing repair
        Done: Block has completed its lifecycle
        Idle: Block is idle (not in use)
        Standby: Block is in standby mode (cold spare)
        Workspace: Block is in workspace (design mode)
        PM: Block is undergoing preventive maintenance
        PMhold: Block is waiting for PM resources
        RepHold: Block is waiting for repair resources
    """
    Running = auto()
    Repairing = auto()
    Done = auto()
    Idle = auto()
    Standby = auto()
    Workspace = auto()
    PM = auto()
    PMhold = auto()
    RepHold = auto()


class EventStatusType(Enum):
    """Operational status of an RBD Event.

    Represents the current state of an event component.
    Source: DObjects.mod line 26

    States:
        Armed: Event is armed and ready to trigger
        Success: Event has triggered successfully
        Failure: Event has failed
    """
    Armed = auto()
    Success = auto()
    Failure = auto()


class NodeStatusType(Enum):
    """Operational status of an RBD Node.

    Represents the current state of a node in the reliability block diagram.
    Source: DObjects.mod line 27

    States:
        AllUp: All paths through node are operational
        NodeStandby: Node is in standby mode
        Degraded: Node is degraded but still functional
        NodeIdle: Node is idle
        NodePM: Node is undergoing preventive maintenance
        Down: Node is down/failed
    """
    AllUp = auto()
    NodeStandby = auto()
    Degraded = auto()
    NodeIdle = auto()
    NodePM = auto()
    Down = auto()


class LinkStatusType(Enum):
    """Operational status of an RBD Link.

    Represents the current state of a link connecting nodes/blocks.
    Source: DObjects.mod line 28

    States:
        LinkUp: Link is operational
        LinkDown: Link is down/failed
        LinkIdle: Link is idle
        LinkStandby: Link is in standby mode
        LinkPM: Link is undergoing preventive maintenance
        LinkDone: Link has completed its lifecycle
    """
    LinkUp = auto()
    LinkDown = auto()
    LinkIdle = auto()
    LinkStandby = auto()
    LinkPM = auto()
    LinkDone = auto()


class ActiveStatusType(Enum):
    """Active status of an RBD component.

    Indicates whether a component is actively participating in the system.
    Source: DObjects.mod line 29

    States:
        Active: Component is active in the system
        Cut: Component is cut from the system (not contributing)
        Linked: Component is linked but may not be active
    """
    Active = auto()
    Cut = auto()
    Linked = auto()


class SparingType(Enum):
    """Sparing strategy for block components.

    Defines how spare components are managed for a block.
    Source: DObjects.mod line 30

    Types:
        Infinite: Unlimited spares available
        Custom: Custom sparing logic
        SparePool: Spares from a shared pool
        ColdPool: Cold spares from a pool
        Resource: Resource-based sparing
        NoSpares: No spares available
    """
    Infinite = auto()
    Custom = auto()
    SparePool = auto()
    ColdPool = auto()
    Resource = auto()
    NoSpares = auto()


class SystemStatusType(Enum):
    """Overall system status.

    Represents the health state of the entire system.
    Source: DRunsim.mod

    States:
        GGreen: System fully operational
        YYellow: System degraded but operational
        RRed: System failed
        DDone: Simulation complete
    """
    GGreen = auto()
    YYellow = auto()
    RRed = auto()
    DDone = auto()


class DistributionType(IntEnum):
    """Statistical distribution types for failure/repair modeling.

    These distribution types are used for modeling failure times,
    repair times, and other stochastic processes in the simulation.

    Values correspond to the distribution indices used in the Modula-2 code.
    """
    Exponential = 4
    Normal = 7
    Uniform = 19
    Weibull = 1
    Lognormal = 2
    Gamma = 3
    Beta = 5
    Erlang = 6
    Triangular = 8
    Empirical = 9
    PointEstimate = 10
    Extreme = 11
    Pearson5 = 12
    Pearson6 = 13
    Poisson = 14
    Binomial = 15
    NegBinomial = 16
    Geometric = 17
    Hypergeometric = 18
    Fixed = 203


class NodeType(IntEnum):
    """Types of nodes in the RBD.

    Defines the logical function of a node in the reliability block diagram.
    """
    Start = 1
    End = 2
    KofN = 3
    Connector = 4
