"""
Unit tests for RBDNodeObj.

Tests the node object implementation extracted from DObjects.mod and IObjects.mod.
"""


from raptor.models.enums import ActiveStatusType, NodeStatusType
from raptor.models.node import RBDNodeObj


class TestRBDNodeObjCreation:
    """Tests for RBDNodeObj creation and initialization."""

    def test_default_creation(self) -> None:
        """Test creating a node with default values."""
        node = RBDNodeObj()
        assert node.id == 0
        assert node.name == "unnamed"
        assert node.type_node == 2
        assert node.status == NodeStatusType.AllUp
        assert node.active_status == ActiveStatusType.Active
        assert node.good_paths == 1

    def test_creation_with_values(self) -> None:
        """Test creating a node with custom values."""
        node = RBDNodeObj(
            id=1,
            name="TestNode",
            type_node=3,
            good_paths=2,
        )
        assert node.id == 1
        assert node.name == "TestNode"
        assert node.type_node == 3
        assert node.good_paths == 2


class TestRBDNodeObjSetters:
    """Tests for RBDNodeObj setter methods."""

    def test_set_name(self) -> None:
        """Test setting node name."""
        node = RBDNodeObj()
        node.set_name("NewName")
        assert node.node_name == "NewName"
        assert node.name == "NewName"

    def test_set_type(self) -> None:
        """Test setting node type."""
        node = RBDNodeObj()
        node.set_type(3)
        assert node.type_node == 3

    def test_set_good_paths(self) -> None:
        """Test setting good paths."""
        node = RBDNodeObj()
        node.set_good_paths(5)
        assert node.good_paths == 5
        assert node.good_paths_required == 5

    def test_set_num(self) -> None:
        """Test setting node number."""
        node = RBDNodeObj()
        node.set_num(42)
        assert node.id == 42

    def test_set_k_of_n(self) -> None:
        """Test setting K-of-N configuration."""
        node = RBDNodeObj()
        node.set_k_of_n(3, 5)
        assert node.good_paths_required == 3

    def test_set_k_of_n_zero_k(self) -> None:
        """Test K-of-N with k=0 (means k=n)."""
        node = RBDNodeObj()
        node.set_k_of_n(0, 5)
        assert node.good_paths_required == 5

    def test_set_location(self) -> None:
        """Test setting node location."""
        node = RBDNodeObj()
        node.set_location(100.5, 200.5)
        assert node.x_position == 100.5
        assert node.y_position == 200.5

    def test_set_go_back(self) -> None:
        """Test setting go-back flag."""
        node = RBDNodeObj()
        node.set_go_back(True)
        assert node.go_back is True


class TestRBDNodeObjPhasing:
    """Tests for RBDNodeObj phasing functionality."""

    def test_set_phases_enabled(self) -> None:
        """Test enabling phasing."""
        node = RBDNodeObj()
        node.set_phases(True, [1, 2, 3])
        assert node.uses_phasing is True
        assert node.phase == [1, 2, 3]

    def test_set_phases_disabled(self) -> None:
        """Test disabling phasing."""
        node = RBDNodeObj()
        node.set_phases(False, None)
        assert node.uses_phasing is False


class TestRBDNodeObjStateTransitions:
    """Tests for RBDNodeObj state transitions."""

    def test_change_node_state(self) -> None:
        """Test changing node state."""
        node = RBDNodeObj()
        node.change_node_state(NodeStatusType.Degraded, ActiveStatusType.Active)
        assert node.status == NodeStatusType.Degraded
        assert node.active_status == ActiveStatusType.Active

    def test_change_phases_to_linked(self) -> None:
        """Test phase change to Linked."""
        node = RBDNodeObj(type_node=5)
        node.change_phases(1, 0)
        assert node.active_status == ActiveStatusType.Linked

    def test_change_phases_to_cut(self) -> None:
        """Test phase change to Cut."""
        node = RBDNodeObj(type_node=5)
        node.change_phases(1, 2)
        assert node.active_status == ActiveStatusType.Cut

    def test_change_phases_to_active(self) -> None:
        """Test phase change to Active."""
        node = RBDNodeObj(type_node=5)
        node.change_phases(1, 1)
        assert node.active_status == ActiveStatusType.Active


class TestRBDNodeObjInitialization:
    """Tests for RBDNodeObj initialization methods."""

    def test_initialize_with_phasing(self) -> None:
        """Test initialization with phasing enabled."""
        node = RBDNodeObj()
        node.uses_phasing = True
        node.phase = [3, 2, 4]
        node.initialize()
        assert node.min_good_paths_req == 2

    def test_initialize_without_phasing(self) -> None:
        """Test initialization without phasing."""
        node = RBDNodeObj()
        node.good_paths = 5
        node.initialize()
        assert node.min_good_paths_req == 5

    def test_set_to_init_values(self) -> None:
        """Test resetting to initial values."""
        node = RBDNodeObj()
        node.status = NodeStatusType.Down
        node.active_status = ActiveStatusType.Cut
        node.state_start_time = 100.0
        node.finished = True

        node.set_to_init_values()

        assert node.status == NodeStatusType.AllUp
        assert node.active_status == ActiveStatusType.Active
        assert node.state_start_time == 0.0
        assert node.finished is False


class TestRBDNodeObjEFPAValues:
    """Tests for RBDNodeObj EFPA/NRBD/Capacity value setters."""

    def test_set_nrbd_values(self) -> None:
        """Test setting NRBD values."""
        node = RBDNodeObj()
        node.set_nrbd_values(3, [1, 2, 3], [10, 20, 30])
        assert node.nrbd_connect_out == 3
        assert node.nrbd_connect_to == [1, 2, 3]
        assert node.nrbd_connect_path == [10, 20, 30]

    def test_set_efpa_values(self) -> None:
        """Test setting EFPA values."""
        node = RBDNodeObj()
        node.set_efpa_values(2, [4, 5], [40, 50])
        assert node.efpa_connect_out == 2
        assert node.efpa_connect_to == [4, 5]
        assert node.efpa_connect_path == [40, 50]

    def test_set_cap_values(self) -> None:
        """Test setting capacity values."""
        node = RBDNodeObj()
        node.set_cap_values(1, [6], [60])
        assert node.cap_connect_out == 1
        assert node.cap_connect_to == [6]
        assert node.cap_connect_path == [60]


class TestRBDNodeObjFlags:
    """Tests for RBDNodeObj flag setters."""

    def test_set_report_node_anal(self) -> None:
        """Test setting report node analysis flag."""
        node = RBDNodeObj()
        node.set_report_node_anal(True)
        assert node.report_node_anal is True

    def test_set_full_flow(self) -> None:
        """Test setting full flow flag."""
        node = RBDNodeObj()
        node.set_full_flow(True)
        assert node.full_flow is True

    def test_set_any_path(self) -> None:
        """Test setting any path flag."""
        node = RBDNodeObj()
        node.set_any_path(True)
        assert node.any_path is True

    def test_set_higher_cold(self) -> None:
        """Test setting higher cold flag."""
        node = RBDNodeObj()
        node.set_higher_cold(True)
        assert node.higher_cold is True

    def test_set_trial_success(self) -> None:
        """Test setting trial success flag."""
        node = RBDNodeObj()
        node.set_trial_success(True)
        assert node.trial_success is True

    def test_set_efpa_tested(self) -> None:
        """Test setting EFPA tested flag."""
        node = RBDNodeObj()
        node.set_efpa_tested(True)
        assert node.efpa_tested is True

    def test_set_cap_node(self) -> None:
        """Test setting capacity node flag."""
        node = RBDNodeObj()
        node.set_cap_node(True)
        assert node.cap_node is True

    def test_set_cap_tested(self) -> None:
        """Test setting capacity tested flag."""
        node = RBDNodeObj()
        node.set_cap_tested(True)
        assert node.cap_tested is True


class TestRBDNodeObjPathArrays:
    """Tests for RBDNodeObj path array methods."""

    def test_update_out_paths_array(self) -> None:
        """Test updating outgoing paths array."""
        node = RBDNodeObj()
        node.update_out_paths_array(1)
        node.update_out_paths_array(2)
        assert node.out_paths_array == [1, 2]

    def test_update_in_paths_array(self) -> None:
        """Test updating incoming paths array."""
        node = RBDNodeObj()
        node.update_in_paths_array(3)
        node.update_in_paths_array(4)
        assert node.in_paths_array == [3, 4]

    def test_reset_local_path_arrays(self) -> None:
        """Test resetting local path arrays."""
        node = RBDNodeObj()
        node.path_fail_value = [1, 2]
        node.path_idle_value = [3, 4]

        node.reset_local_path_arrays()

        assert node.path_fail_value == []
        assert node.path_idle_value == []
        assert node.path_standby_value == []
        assert node.path_run_value == []
        assert node.path_max_value == []
        assert node.path_pm_value == []


class TestRBDNodeObjHelpers:
    """Tests for RBDNodeObj helper methods."""

    def test_is_start_node(self) -> None:
        """Test start node detection."""
        node = RBDNodeObj(type_node=1)
        assert node.is_start_node() is True

        node2 = RBDNodeObj(type_node=2)
        assert node2.is_start_node() is False

    def test_is_end_node(self) -> None:
        """Test end node detection."""
        node = RBDNodeObj(type_node=3)
        assert node.is_end_node() is True

        node2 = RBDNodeObj(type_node=2)
        assert node2.is_end_node() is False

    def test_is_in_node(self) -> None:
        """Test IN node detection."""
        node = RBDNodeObj(type_node=4)
        assert node.is_in_node() is True

    def test_is_out_node(self) -> None:
        """Test OUT node detection."""
        node = RBDNodeObj(type_node=5)
        assert node.is_out_node() is True

    def test_is_operational(self) -> None:
        """Test operational status check."""
        node = RBDNodeObj()
        node.status = NodeStatusType.AllUp
        assert node.is_operational() is True

        node.status = NodeStatusType.Degraded
        assert node.is_operational() is True

        node.status = NodeStatusType.Down
        assert node.is_operational() is False

    def test_set_num_good_paths(self) -> None:
        """Test setting number of good paths."""
        node = RBDNodeObj()
        node.set_num_good_paths(5)
        assert node.num_good_paths == 5

    def test_set_k_star(self) -> None:
        """Test setting K* value."""
        node = RBDNodeObj()
        node.set_k_star(3)
        assert node.k_star == 3

    def test_reset_node_flow(self) -> None:
        """Test resetting node flow."""
        node = RBDNodeObj()
        node.node_flow = 100
        node.reset_node_flow()
        assert node.node_flow == 0
