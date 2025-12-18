"""
Unit tests for RBDHierObj.

Tests the hierarchy object implementation extracted from DObjects.mod and IObjects.mod.
"""


from raptor.models.enums import NodeStatusType
from raptor.models.hierarchy import RBDHierObj


class TestRBDHierObjCreation:
    """Tests for RBDHierObj creation and initialization."""

    def test_default_creation(self) -> None:
        """Test creating a hierarchy with default values."""
        hier = RBDHierObj()
        assert hier.id == 0
        assert hier.name == "unnamed"
        assert hier.status == NodeStatusType.AllUp
        assert hier.level == 0
        assert hier.zoom == 1.0

    def test_creation_with_values(self) -> None:
        """Test creating a hierarchy with custom values."""
        hier = RBDHierObj(
            id=1,
            name="TestHier",
            level=2,
            in_id=10,
            out_id=20,
        )
        assert hier.id == 1
        assert hier.name == "TestHier"
        assert hier.level == 2
        assert hier.in_id == 10
        assert hier.out_id == 20


class TestRBDHierObjSetters:
    """Tests for RBDHierObj setter methods."""

    def test_set_name(self) -> None:
        """Test setting hierarchy name."""
        hier = RBDHierObj()
        hier.set_name("NewName")
        assert hier.name == "NewName"

    def test_set_zoom(self) -> None:
        """Test setting zoom level."""
        hier = RBDHierObj()
        hier.set_zoom(2.5)
        assert hier.zoom == 2.5

    def test_set_level(self) -> None:
        """Test setting hierarchy level."""
        hier = RBDHierObj()
        hier.set_level(3)
        assert hier.level == 3

    def test_set_connect_to_node(self) -> None:
        """Test setting connected to node flag."""
        hier = RBDHierObj()
        hier.set_connect_to_node(True)
        assert hier.is_connected_node is True

    def test_set_in_id(self) -> None:
        """Test setting IN node ID."""
        hier = RBDHierObj()
        hier.set_in_id(15)
        assert hier.in_id == 15

    def test_set_out_id(self) -> None:
        """Test setting OUT node ID."""
        hier = RBDHierObj()
        hier.set_out_id(25)
        assert hier.out_id == 25

    def test_set_x_center(self) -> None:
        """Test setting X center."""
        hier = RBDHierObj()
        hier.set_x_center(100.5)
        assert hier.x_center == 100.5

    def test_set_y_center(self) -> None:
        """Test setting Y center."""
        hier = RBDHierObj()
        hier.set_y_center(200.5)
        assert hier.y_center == 200.5

    def test_set_location(self) -> None:
        """Test setting location."""
        hier = RBDHierObj()
        hier.set_location(50.0, 75.0)
        assert hier.x_position == 50.0
        assert hier.y_position == 75.0

    def test_set_origin(self) -> None:
        """Test setting origin."""
        hier = RBDHierObj()
        hier.set_origin(10.0, 20.0)
        assert hier.x_origin == 10.0
        assert hier.y_origin == 20.0

    def test_set_old_id(self) -> None:
        """Test setting old ID."""
        hier = RBDHierObj()
        hier.set_old_id(99)
        assert hier.old_id == 99

    def test_set_my_depth(self) -> None:
        """Test setting depth."""
        hier = RBDHierObj()
        hier.set_my_depth(4)
        assert hier.my_depth == 4


class TestRBDHierObjStateTransitions:
    """Tests for RBDHierObj state transitions."""

    def test_change_status(self) -> None:
        """Test changing hierarchy status."""
        hier = RBDHierObj()
        hier.change_status(NodeStatusType.Degraded)
        assert hier.status == NodeStatusType.Degraded


class TestRBDHierObjDSIStatus:
    """Tests for RBDHierObj DSI (Degraded Status Indicator) functionality."""

    def test_change_dsi_status_to_down(self) -> None:
        """Test DSI status change to Down."""
        hier = RBDHierObj()
        hier.change_dsi_status(0, 0, 0, 0, 0, 1)
        assert hier.dsi_reds == 1
        assert hier.dsi_state == NodeStatusType.Down

    def test_change_dsi_status_to_pm(self) -> None:
        """Test DSI status change to NodePM."""
        hier = RBDHierObj()
        hier.change_dsi_status(0, 0, 0, 0, 1, 0)
        assert hier.dsi_oranges == 1
        assert hier.dsi_state == NodeStatusType.NodePM

    def test_change_dsi_status_to_idle(self) -> None:
        """Test DSI status change to NodeIdle."""
        hier = RBDHierObj()
        hier.change_dsi_status(0, 0, 0, 1, 0, 0)
        assert hier.dsi_siennas == 1
        assert hier.dsi_state == NodeStatusType.NodeIdle

    def test_change_dsi_status_to_degraded(self) -> None:
        """Test DSI status change to Degraded."""
        hier = RBDHierObj()
        hier.change_dsi_status(0, 0, 1, 0, 0, 0)
        assert hier.dsi_yellows == 1
        assert hier.dsi_state == NodeStatusType.Degraded

    def test_change_dsi_status_to_standby(self) -> None:
        """Test DSI status change to NodeStandby."""
        hier = RBDHierObj()
        hier.change_dsi_status(0, 1, 0, 0, 0, 0)
        assert hier.dsi_blues == 1
        assert hier.dsi_state == NodeStatusType.NodeStandby

    def test_change_dsi_status_to_allup(self) -> None:
        """Test DSI status change to AllUp."""
        hier = RBDHierObj()
        hier.change_dsi_status(1, 0, 0, 0, 0, 0)
        assert hier.dsi_state == NodeStatusType.AllUp

    def test_dsi_priority_red_over_orange(self) -> None:
        """Test that red status takes priority over orange."""
        hier = RBDHierObj()
        hier.change_dsi_status(0, 0, 0, 0, 1, 1)
        assert hier.dsi_state == NodeStatusType.Down


class TestRBDHierObjFailureTracking:
    """Tests for RBDHierObj failure tracking."""

    def test_inc_num_failed(self) -> None:
        """Test incrementing failed count."""
        hier = RBDHierObj()
        hier.inc_num_failed()
        hier.inc_num_failed()
        assert hier.num_currently_failed == 2

    def test_dec_num_failed(self) -> None:
        """Test decrementing failed count."""
        hier = RBDHierObj()
        hier.num_currently_failed = 3
        hier.dec_num_failed()
        assert hier.num_currently_failed == 2


class TestRBDHierObjInitialization:
    """Tests for RBDHierObj initialization methods."""

    def test_set_to_init_values(self) -> None:
        """Test resetting to initial values."""
        hier = RBDHierObj()
        hier.status = NodeStatusType.Down
        hier.dsi_state = NodeStatusType.Down
        hier.num_currently_failed = 5
        hier.dsi_reds = 3
        hier.dsi_yellows = 2

        hier.set_to_init_values()

        assert hier.status == NodeStatusType.AllUp
        assert hier.dsi_state == NodeStatusType.AllUp
        assert hier.num_currently_failed == 0
        assert hier.dsi_reds == 0
        assert hier.dsi_yellows == 0
        assert hier.dsi_blues == 0
        assert hier.dsi_siennas == 0
        assert hier.dsi_oranges == 0

    def test_create_child_group(self) -> None:
        """Test creating child group."""
        hier = RBDHierObj()
        hier.child_group = [1, 2, 3]
        hier.create_child_group()
        assert hier.child_group == []


class TestRBDHierObjChildManagement:
    """Tests for RBDHierObj child management."""

    def test_add_child(self) -> None:
        """Test adding child objects."""
        hier = RBDHierObj()
        hier.add_child(10)
        hier.add_child(20)
        assert hier.child_group == [10, 20]

    def test_remove_child(self) -> None:
        """Test removing child objects."""
        hier = RBDHierObj()
        hier.child_group = [10, 20, 30]
        hier.remove_child(20)
        assert hier.child_group == [10, 30]

    def test_remove_nonexistent_child(self) -> None:
        """Test removing nonexistent child (should not raise)."""
        hier = RBDHierObj()
        hier.child_group = [10, 20]
        hier.remove_child(99)
        assert hier.child_group == [10, 20]


class TestRBDHierObjMassEdit:
    """Tests for RBDHierObj mass edit functionality."""

    def test_mass_edit_phasing(self) -> None:
        """Test mass edit phasing."""
        hier = RBDHierObj()
        hier.mass_edit_hier(True, True, False, False, 0, "", "", "")
        assert hier.uses_phasing is True

    def test_mass_edit_dependency(self) -> None:
        """Test mass edit dependency."""
        hier = RBDHierObj()
        hier.mass_edit_hier(False, False, True, False, 5, "local", "", "")
        assert hier.dependency_num == 5
        assert hier.dep_type == "local"

    def test_mass_edit_name_prefix(self) -> None:
        """Test mass edit name with prefix."""
        hier = RBDHierObj()
        hier.name = "Original"
        result = hier.mass_edit_hier(False, False, False, True, 0, "", "prefix", "Pre_")
        assert hier.name == "Pre_Original"
        assert result is False

    def test_mass_edit_name_suffix(self) -> None:
        """Test mass edit name with suffix."""
        hier = RBDHierObj()
        hier.name = "Original"
        result = hier.mass_edit_hier(False, False, False, True, 0, "", "suffix", "_Suf")
        assert hier.name == "Original_Suf"
        assert result is False

    def test_mass_edit_name_replace(self) -> None:
        """Test mass edit name with replace."""
        hier = RBDHierObj()
        hier.name = "Original"
        result = hier.mass_edit_hier(False, False, False, True, 0, "", "replace", "NewName")
        assert hier.name == "NewName"
        assert result is False

    def test_mass_edit_name_too_long(self) -> None:
        """Test mass edit name truncation warning."""
        hier = RBDHierObj()
        hier.name = "Original"
        result = hier.mass_edit_hier(
            False, False, False, True, 0, "", "prefix",
            "VeryLongPrefixThatWillExceedLimit"
        )
        assert hier.name == "Original"
        assert result is True


class TestRBDHierObjHelpers:
    """Tests for RBDHierObj helper methods."""

    def test_is_operational(self) -> None:
        """Test operational status check."""
        hier = RBDHierObj()
        hier.status = NodeStatusType.AllUp
        assert hier.is_operational() is True

        hier.status = NodeStatusType.Degraded
        assert hier.is_operational() is True

        hier.status = NodeStatusType.Down
        assert hier.is_operational() is False

    def test_has_failures(self) -> None:
        """Test failure check."""
        hier = RBDHierObj()
        assert hier.has_failures() is False

        hier.num_currently_failed = 1
        assert hier.has_failures() is True

        hier.num_currently_failed = 0
        hier.dsi_reds = 1
        assert hier.has_failures() is True

    def test_calculate_depth(self) -> None:
        """Test depth calculation."""
        hier = RBDHierObj()
        hier.my_depth = 3
        assert hier.calculate_depth() == 3
