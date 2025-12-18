"""
Unit tests for LinkObj.

Tests the link object implementation extracted from DObjects.mod and IObjects.mod.
"""


from raptor.models.enums import LinkStatusType
from raptor.models.link import LinkObj


class TestLinkObjCreation:
    """Tests for LinkObj creation and initialization."""

    def test_default_creation(self) -> None:
        """Test creating a link with default values."""
        link = LinkObj()
        assert link.id == 0
        assert link.status == LinkStatusType.LinkUp
        assert link.connect_from_id == 0
        assert link.connect_to_id == 0
        assert link.active is True

    def test_creation_with_values(self) -> None:
        """Test creating a link with custom values."""
        link = LinkObj(
            id=1,
            connect_from_id=10,
            connect_to_id=20,
            nom_flow=100,
            max_flow=200,
        )
        assert link.id == 1
        assert link.connect_from_id == 10
        assert link.connect_to_id == 20
        assert link.nom_flow == 100
        assert link.max_flow == 200


class TestLinkObjInitialization:
    """Tests for LinkObj initialization methods."""

    def test_link_init(self) -> None:
        """Test link initialization with arrays."""
        link = LinkObj()
        link.link_init(
            [1, 2, 100, 200],
            [0.9, 5.0, 10.0]
        )
        assert link.cold_priority == 1
        assert link.cap_priority == 2
        assert link.nom_flow == 100
        assert link.max_flow == 200
        assert link.auto_switch_prob == 0.9
        assert link.auto_switch_time == 5.0
        assert link.manual_switch_time == 10.0

    def test_set_to_init_values(self) -> None:
        """Test resetting to initial values."""
        link = LinkObj()
        link.status = LinkStatusType.LinkDown
        link.actual_flow = 50
        link.flowing = True
        link.switch_completed = True
        link.active = False

        link.set_to_init_values()

        assert link.status == LinkStatusType.LinkUp
        assert link.actual_flow == 0
        assert link.flowing is False
        assert link.switch_completed is False
        assert link.active is True


class TestLinkObjSetters:
    """Tests for LinkObj setter methods."""

    def test_set_id(self) -> None:
        """Test setting link ID."""
        link = LinkObj()
        link.set_id("Link1", 42)
        assert link.id == 42

    def test_set_selected(self) -> None:
        """Test setting selection state."""
        link = LinkObj()
        link.set_selected(True)
        assert link.selected is True

    def test_set_connections(self) -> None:
        """Test setting connection endpoints."""
        link = LinkObj()
        link.set_connections(10, 20, "RBDBlock", "RBDNode")
        assert link.connect_from_id == 10
        assert link.connect_to_id == 20
        assert link.connect_f_ref == "RBDBlock"
        assert link.connect_t_ref == "RBDNode"

    def test_change_link_status(self) -> None:
        """Test changing link status."""
        link = LinkObj()
        link.change_link_status(LinkStatusType.LinkDown)
        assert link.status == LinkStatusType.LinkDown

    def test_set_actual_flow(self) -> None:
        """Test setting actual flow."""
        link = LinkObj()
        link.set_actual_flow(75)
        assert link.actual_flow == 75

    def test_set_avail_flow(self) -> None:
        """Test setting available flow."""
        link = LinkObj()
        link.set_avail_flow(50)
        assert link.avail_flow == 50


class TestLinkObjColdStandbySetters:
    """Tests for LinkObj cold standby setters."""

    def test_set_cold_vals(self) -> None:
        """Test setting cold standby values."""
        link = LinkObj()
        link.set_cold_vals(1, 0.95, 3.0, 8.0)
        assert link.cold_priority == 1
        assert link.auto_switch_prob == 0.95
        assert link.auto_switch_time == 3.0
        assert link.manual_switch_time == 8.0


class TestLinkObjFlowSetters:
    """Tests for LinkObj flow setters."""

    def test_set_flow_in_vals(self) -> None:
        """Test setting flow input values."""
        link = LinkObj()
        link.set_flow_in_vals(100, 200)
        assert link.nom_flow == 100
        assert link.max_flow == 200

    def test_set_sim_flow_vals(self) -> None:
        """Test setting simulation flow values."""
        link = LinkObj()
        link.set_sim_flow_vals(150, 250)
        assert link.sim_nom_flow == 150
        assert link.sim_max_flow == 250

    def test_set_send_amount(self) -> None:
        """Test setting send amount."""
        link = LinkObj()
        link.set_send_amount(75)
        assert link.send_amount == 75


class TestLinkObjCapacitySetters:
    """Tests for LinkObj capacity setters."""

    def test_set_cap_priority(self) -> None:
        """Test setting capacity priority."""
        link = LinkObj()
        link.set_cap_priority(5)
        assert link.cap_priority == 5

    def test_set_sim_cap_priority(self) -> None:
        """Test setting simulation capacity priority."""
        link = LinkObj()
        link.set_sim_cap_priority(3)
        assert link.sim_cap_priority == 3


class TestLinkObjConnectionSetters:
    """Tests for LinkObj connection setters."""

    def test_set_e_connect_to_id(self) -> None:
        """Test setting effective connect-to ID."""
        link = LinkObj()
        link.set_e_connect_to_id(30)
        assert link.e_connect_to_id == 30

    def test_set_e_connect_from_id(self) -> None:
        """Test setting effective connect-from ID."""
        link = LinkObj()
        link.set_e_connect_from_id(15)
        assert link.e_connect_from_id == 15

    def test_set_e_connect_t_ref(self) -> None:
        """Test setting effective connect-to reference."""
        link = LinkObj()
        link.set_e_connect_t_ref("RBDNode")
        assert link.e_connect_t_ref == "RBDNode"

    def test_set_e_connect_f_ref(self) -> None:
        """Test setting effective connect-from reference."""
        link = LinkObj()
        link.set_e_connect_f_ref("RBDBlock")
        assert link.e_connect_f_ref == "RBDBlock"

    def test_set_parent_id(self) -> None:
        """Test setting parent ID."""
        link = LinkObj()
        link.set_parent_id(100)
        assert link.parent_id == 100

    def test_set_dep_link(self) -> None:
        """Test setting dependency link."""
        link = LinkObj()
        link.set_dep_link(25)
        assert link.dep_link == 25


class TestLinkObjFlagSetters:
    """Tests for LinkObj flag setters."""

    def test_set_active_link(self) -> None:
        """Test setting active link flag."""
        link = LinkObj()
        link.set_active_link(False)
        assert link.active is False

    def test_set_sb_link(self) -> None:
        """Test setting standby link flag."""
        link = LinkObj()
        link.set_sb_link(True)
        assert link.sb_link is True

    def test_set_stuck_on(self) -> None:
        """Test setting stuck on flag."""
        link = LinkObj()
        link.set_stuck_on(True)
        assert link.stuck_on is True

    def test_set_path_full(self) -> None:
        """Test setting path full flag."""
        link = LinkObj()
        link.set_path_full(True)
        assert link.path_full is True


class TestLinkObjSiblings:
    """Tests for LinkObj sibling management."""

    def test_add_family_member(self) -> None:
        """Test adding sibling links."""
        link = LinkObj()
        link.add_family_member(5)
        link.add_family_member(10)
        assert link.siblings_group == [5, 10]
        assert link.has_siblings is True


class TestLinkObjHelpers:
    """Tests for LinkObj helper methods."""

    def test_is_operational(self) -> None:
        """Test operational status check."""
        link = LinkObj()
        link.status = LinkStatusType.LinkUp
        assert link.is_operational() is True

        link.status = LinkStatusType.LinkDown
        assert link.is_operational() is False

    def test_is_failed(self) -> None:
        """Test failed status check."""
        link = LinkObj()
        link.status = LinkStatusType.LinkDown
        assert link.is_failed() is True

        link.status = LinkStatusType.LinkUp
        assert link.is_failed() is False

    def test_is_standby(self) -> None:
        """Test standby status check."""
        link = LinkObj()
        link.status = LinkStatusType.LinkStandby
        assert link.is_standby() is True

        link.status = LinkStatusType.LinkUp
        assert link.is_standby() is False

    def test_can_carry_flow(self) -> None:
        """Test flow capability check."""
        link = LinkObj()
        link.status = LinkStatusType.LinkUp
        assert link.can_carry_flow() is True

        link.status = LinkStatusType.LinkStandby
        assert link.can_carry_flow() is True

        link.status = LinkStatusType.LinkDown
        assert link.can_carry_flow() is False

    def test_get_remaining_capacity(self) -> None:
        """Test remaining capacity calculation."""
        link = LinkObj()
        link.max_flow = 100
        link.actual_flow = 30
        assert link.get_remaining_capacity() == 70

    def test_check_valid_link(self) -> None:
        """Test link validation."""
        link = LinkObj()
        is_valid, error_msg = link.check_valid_link(1, "INTO")
        assert is_valid is True
        assert error_msg == ""
