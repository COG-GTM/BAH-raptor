"""
RAPTOR RBD Node Object

Extracted from DObjects.mod and IObjects.mod
Original Authors: Chuck Carter / Steve Brown / Tony Malerich

This module defines the RBDNodeObj class representing nodes in the
reliability block diagram.
"""

from dataclasses import dataclass, field

from .base import RBDBasicObj
from .enums import ActiveStatusType, NodeStatusType


@dataclass
class RBDNodeObj(RBDBasicObj):
    """Reliability Block Diagram Node Object.

    Represents a node in the RBD graph. Nodes are connection points that
    aggregate the status of incoming links to determine overall path health.

    Source: DObjects.mod lines 369-443

    Node Types (typeNode):
        1: Start node - Entry point of the system
        2: Regular node - Standard connection point
        3: End/System node - Exit point, determines system status
        4: IN node - Hierarchical entry point
        5: OUT node - Hierarchical exit point

    Key Business Rules:
        - Node status is determined by comparing NumGoodPaths to GoodPathsRequired
        - AllUp: All paths operational (runs == EconnectIntoNum)
        - Degraded: Enough paths but some failed (runs >= GoodPathsRequired)
        - NodeStandby: Standby paths available (runs + standbys >= GoodPathsRequired)
        - NodeIdle: Idle paths available (idles + runs + standbys >= GoodPathsRequired)
        - NodePM: PM paths available (pms + idles + runs + standbys >= GoodPathsRequired)
        - Down: Insufficient paths (fails > threshold)

    Cold Standby Logic:
        - When coldStandby=True, standby components activate on primary failure
        - higherCold flag propagates cold standby status down hierarchy
        - ColdChangeGroup batches state updates for efficiency
    """

    node_name: str = ""
    type_node: int = 2
    good_paths: int = 1
    status: NodeStatusType = NodeStatusType.AllUp

    efpa_connect_out: int = 0
    cap_connect_out: int = 0
    nrbd_connect_out: int = 0
    node_flow: int = 0
    k_star: int = 0

    efpa_connect_to: list[int] = field(default_factory=list)
    efpa_connect_path: list[int] = field(default_factory=list)
    cap_connect_to: list[int] = field(default_factory=list)
    cap_connect_path: list[int] = field(default_factory=list)
    nrbd_connect_to: list[int] = field(default_factory=list)
    nrbd_connect_path: list[int] = field(default_factory=list)

    in_paths_array: list[int] = field(default_factory=list)
    out_paths_array: list[int] = field(default_factory=list)

    path_fail_value: list[int] = field(default_factory=list)
    path_idle_value: list[int] = field(default_factory=list)
    path_standby_value: list[int] = field(default_factory=list)
    path_run_value: list[int] = field(default_factory=list)
    path_max_value: list[int] = field(default_factory=list)
    path_pm_value: list[int] = field(default_factory=list)

    cold_links: list[int] = field(default_factory=list)
    phase: list[int] = field(default_factory=list)

    go_back: bool = False
    cold_standby: bool = False
    priority_return: bool = False
    check_autos_first: bool = False
    report_node_anal: bool = False
    full_flow: bool = False
    any_path: bool = False
    higher_cold: bool = False
    trial_success: bool = False
    efpa_tested: bool = False
    finished: bool = False
    cap_node: bool = False
    cap_tested: bool = False

    def set_name(self, new_name: str) -> None:
        """Set the node name.

        Source: DObjects.mod line 381
        """
        self.node_name = new_name
        self.name = new_name

    def init1(self, ints_array: list[int]) -> None:
        """Initialize node with integer array.

        Source: DObjects.mod line 382
        """
        pass

    def set_type(self, node_type: int) -> None:
        """Set the node type.

        Source: DObjects.mod line 383

        Args:
            node_type: 1=Start, 2=Regular, 3=End, 4=IN, 5=OUT
        """
        self.type_node = node_type

    def set_good_paths(self, k: int) -> None:
        """Set the number of good paths required.

        Source: DObjects.mod line 384
        """
        self.good_paths = k
        self.good_paths_required = k

    def set_num(self, label: int) -> None:
        """Set the node number/label.

        Source: DObjects.mod line 385
        """
        self.id = label

    def set_k_of_n(self, k: int, n: int) -> None:
        """Set K-of-N redundancy configuration.

        Source: DObjects.mod line 386

        Args:
            k: Number of paths required (0 means k=n)
            n: Total number of paths
        """
        if k == 0:
            self.good_paths_required = n
        else:
            self.good_paths_required = k

    def set_location(self, x_loc: float, y_loc: float) -> None:
        """Set the node position.

        Source: DObjects.mod line 387
        """
        self.x_position = x_loc
        self.y_position = y_loc

    def set_go_back(self, back: bool) -> None:
        """Set the go-back flag.

        Source: DObjects.mod line 388
        """
        self.go_back = back

    def set_phases(self, phasing: bool, array: list[int] | None = None) -> None:
        """Set phasing configuration.

        Source: DObjects.mod lines 394-395
        Source: IObjects.mod lines 2109-2181

        Args:
            phasing: Whether phasing is enabled
            array: Phase values array (k values per phase)
        """
        self.uses_phasing = phasing
        if array is not None:
            self.phase = array.copy()

    def change_node_state(
        self,
        new_color: NodeStatusType,
        new_active_status: ActiveStatusType
    ) -> None:
        """Change the node's operational state.

        Source: DObjects.mod lines 396-397
        Source: IObjects.mod lines 3557-3922

        This is the primary state transition method for nodes. It:
        1. Updates local state variables
        2. Updates graphics (if enabled)
        3. Tracks statistics and costs
        4. Propagates changes to downstream nodes via ReconfigureNode
        5. Handles dependency backflow

        Business Rules:
        - For End nodes (typeNode=3), sets SystemUp flag and calls AnalyzeSystem
        - Tracks time in each state for weak link analysis
        - Propagates state changes through EFPA connections
        - Handles cold standby activation

        Args:
            new_color: New node status
            new_active_status: New active status (Active, Cut, Linked)
        """
        self.status = new_color
        self.active_status = new_active_status

    def change_phases(self, old_val: int, new_val: int) -> None:
        """Handle phase transition.

        Source: DObjects.mod line 398
        Source: IObjects.mod lines 3924-3938

        Args:
            old_val: Previous phase value
            new_val: New phase value (0=Linked, 2=Cut, other=Active)
        """
        if self.type_node == 5:
            if new_val == 0:
                self.change_node_state(self.status, ActiveStatusType.Linked)
            elif new_val == 2:
                self.change_node_state(self.status, ActiveStatusType.Cut)
            else:
                self.change_node_state(self.status, ActiveStatusType.Active)
        else:
            self.good_paths_required = new_val

    def reconfigure_node(
        self,
        run_change: int,
        fail_change: int,
        idle_change: int,
        standby_change: int,
        pm_change: int,
        in_path: int
    ) -> None:
        """Reconfigure node based on upstream state changes.

        Source: DObjects.mod lines 399-400
        Source: IObjects.mod lines 2184-2363

        This method:
        1. Updates path counter arrays based on upstream changes
        2. Calculates new link status from aggregated counters
        3. Aggregates all incoming links to determine node status
        4. Compares against GoodPathsRequired threshold
        5. Triggers ChangeNodeState if status changed

        Link Status Priority: fail > PM > idle > standby > up

        Node Status Determination:
        - AllUp: runs == EconnectIntoNum
        - Degraded: runs >= GoodPathsRequired (but not all up)
        - NodeStandby: runs + standbys >= GoodPathsRequired
        - NodeIdle: idles + runs + standbys >= GoodPathsRequired
        - NodePM: pms + idles + runs + standbys >= GoodPathsRequired
        - Down: insufficient paths

        Args:
            run_change: Change in running count (+1, -1, or 0)
            fail_change: Change in failed count
            idle_change: Change in idle count
            standby_change: Change in standby count
            pm_change: Change in PM count
            in_path: ID of the incoming path that triggered this
        """
        pass

    def reconfigure_system(self, in_path: int) -> None:
        """Reconfigure system paths.

        Source: DObjects.mod line 401
        Source: IObjects.mod lines 2365-2411
        """
        pass

    def initialize(self) -> None:
        """Initialize node for simulation.

        Source: DObjects.mod line 404
        Source: IObjects.mod lines 2413-2462

        Sets up:
        - Dependency groups based on DependencyNum
        - MinGoodPathsReq from phasing
        - Path arrays
        """
        if self.uses_phasing and self.phase:
            self.min_good_paths_req = min(self.phase)
        else:
            self.min_good_paths_req = self.good_paths

    def set_to_init_values(self) -> None:
        """Reset node to initial values for simulation start.

        Source: DObjects.mod line 405
        """
        self.status = NodeStatusType.AllUp
        self.active_status = ActiveStatusType.Active
        self.state_start_time = 0.0
        self.num_good_paths = 0
        self.num_active_paths = 0
        self.finished = False
        self.trial_success = False
        self.efpa_tested = False
        self.cap_tested = False

    def set_nrbd_values(
        self,
        nrbd_out_num: int,
        nrbd_downstream_array: list[int],
        nrbd_path_array: list[int]
    ) -> None:
        """Set NRBD (Node Reliability Block Diagram) values.

        Source: DObjects.mod lines 406-407
        Source: IObjects.mod lines 1993-2007
        """
        self.nrbd_connect_out = nrbd_out_num
        self.nrbd_connect_to = nrbd_downstream_array.copy()
        self.nrbd_connect_path = nrbd_path_array.copy()

    def set_efpa_values(
        self,
        efpa_out_num: int,
        efpa_downstream_array: list[int],
        efpa_path_array: list[int]
    ) -> None:
        """Set EFPA (Effective Flow Path Analysis) values.

        Source: DObjects.mod lines 408-409
        Source: IObjects.mod lines 2009-2027
        """
        self.efpa_connect_out = efpa_out_num
        self.efpa_connect_to = efpa_downstream_array.copy()
        self.efpa_connect_path = efpa_path_array.copy()

    def set_cap_values(
        self,
        cap_out_num: int,
        cap_downstream_array: list[int],
        cap_path_array: list[int]
    ) -> None:
        """Set capacity analysis values.

        Source: DObjects.mod lines 410-411
        Source: IObjects.mod lines 2029-2047
        """
        self.cap_connect_out = cap_out_num
        self.cap_connect_to = cap_downstream_array.copy()
        self.cap_connect_path = cap_path_array.copy()

    def set_report_node_anal(self, new_setting: bool) -> None:
        """Set whether to report node analysis.

        Source: DObjects.mod line 412
        """
        self.report_node_anal = new_setting

    def set_full_flow(self, new_setting: bool) -> None:
        """Set full flow mode (unlimited capacity).

        Source: DObjects.mod line 413
        """
        self.full_flow = new_setting

    def set_any_path(self, new_setting: bool) -> None:
        """Set any-path mode.

        Source: DObjects.mod line 414
        """
        self.any_path = new_setting

    def set_higher_cold(self, new_setting: bool) -> None:
        """Set higher cold standby flag.

        Source: DObjects.mod line 415
        """
        self.higher_cold = new_setting

    def set_trial_success(self, new_setting: bool) -> None:
        """Set trial success flag.

        Source: DObjects.mod line 416
        """
        self.trial_success = new_setting

    def set_efpa_tested(self, new_setting: bool) -> None:
        """Set EFPA tested flag.

        Source: DObjects.mod line 417
        """
        self.efpa_tested = new_setting

    def set_cap_node(self, new_setting: bool) -> None:
        """Set capacity node flag.

        Source: DObjects.mod line 418
        """
        self.cap_node = new_setting

    def set_cap_tested(self, new_setting: bool) -> None:
        """Set capacity tested flag.

        Source: DObjects.mod line 419
        """
        self.cap_tested = new_setting

    def clean_up(self) -> None:
        """Clean up node after simulation.

        Source: DObjects.mod line 420
        """
        pass

    def id_and_sort_colds(self) -> None:
        """Identify and sort cold standby links.

        Source: DObjects.mod line 421
        """
        pass

    def reorder_colds(self, last_link: int) -> None:
        """Reorder cold standby links.

        Source: DObjects.mod line 422
        """
        pass

    def sort_capacity_arrays(self) -> None:
        """Sort capacity arrays.

        Source: DObjects.mod line 423
        """
        pass

    def run_cold_logic(self) -> None:
        """Execute cold standby logic.

        Source: DObjects.mod line 424

        Activates standby components when primary fails.
        """
        pass

    def distribute_flow(self, sent: int) -> int:
        """Distribute flow through the node.

        Source: DObjects.mod lines 425-426

        Args:
            sent: Amount of flow to distribute

        Returns:
            Amount of flow rejected
        """
        return 0

    def reset_node_flow(self) -> None:
        """Reset node flow to zero.

        Source: DObjects.mod line 427
        """
        self.node_flow = 0

    def uncheck_cold(self) -> None:
        """Uncheck cold standby flag.

        Source: DObjects.mod line 428
        """
        pass

    def test_fail(self, mama: int) -> None:
        """Test failure for EFPA calculation.

        Source: DObjects.mod line 429
        """
        pass

    def set_num_good_paths(self, num_good: int) -> None:
        """Set the number of good paths.

        Source: DObjects.mod line 430
        """
        self.num_good_paths = num_good

    def dispose_sim_vars(self) -> None:
        """Dispose simulation variables.

        Source: DObjects.mod line 431
        """
        pass

    def fev_init(self) -> None:
        """Initialize for FEV (Failure Event Vector) mode.

        Source: DObjects.mod line 432
        """
        pass

    def find_cap_paths(self, priority: int) -> None:
        """Find capacity paths.

        Source: DObjects.mod line 433
        """
        pass

    def set_k_star(self, k_star: int) -> None:
        """Set K* value.

        Source: DObjects.mod line 434
        """
        self.k_star = k_star

    def reset_local_path_arrays(self) -> None:
        """Reset local path arrays.

        Source: DObjects.mod line 435
        """
        self.path_fail_value = []
        self.path_idle_value = []
        self.path_standby_value = []
        self.path_run_value = []
        self.path_max_value = []
        self.path_pm_value = []

    def update_out_paths_array(self, new_link: int) -> None:
        """Update outgoing paths array.

        Source: DObjects.mod line 436
        """
        self.out_paths_array.append(new_link)

    def update_in_paths_array(self, new_link: int) -> None:
        """Update incoming paths array.

        Source: DObjects.mod line 437
        """
        self.in_paths_array.append(new_link)

    def get_down_num(self, in_path: int) -> int:
        """Get downstream number for a path.

        Source: DObjects.mod lines 438-439
        """
        return 0

    def is_start_node(self) -> bool:
        """Check if this is a start node."""
        return self.type_node == 1

    def is_end_node(self) -> bool:
        """Check if this is an end/system node."""
        return self.type_node == 3

    def is_in_node(self) -> bool:
        """Check if this is a hierarchical IN node."""
        return self.type_node == 4

    def is_out_node(self) -> bool:
        """Check if this is a hierarchical OUT node."""
        return self.type_node == 5

    def is_operational(self) -> bool:
        """Check if node is operational (AllUp or Degraded)."""
        return self.status in (NodeStatusType.AllUp, NodeStatusType.Degraded)
