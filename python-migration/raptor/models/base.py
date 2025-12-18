"""
RAPTOR Base Object Classes

Extracted from DObjects.mod - RBDBasicObj definition
Original Authors: Chuck Carter / Steve Brown / Tony Malerich

This module defines the base class for all RBD objects (nodes, blocks, events, hierarchies).
"""

from dataclasses import dataclass, field

from .enums import ActiveStatusType, NodeStatusType


@dataclass
class RBDBasicObj:
    """Base class for all RBD objects.

    This class contains common attributes shared by nodes, blocks, events,
    and hierarchical objects in the reliability block diagram.

    Source: DObjects.mod lines 65-108

    Attributes:
        id: Unique identifier for the object
        name: Display name of the object
        active_status: Whether the object is Active, Cut, or Linked
        x_position: X coordinate in the diagram
        y_position: Y coordinate in the diagram

        Connection tracking:
        - connect_into_num: Number of incoming connections
        - connect_out_of_num: Number of outgoing connections
        - connect_to_ids: Array of connected object IDs
        - connect_to_refs: Array of connected object type references

        Dependency tracking:
        - dependency_num: ID of dependency source (-2=system, -1=local, >0=specific)
        - sim_dependency_num: Resolved dependency ID for simulation
        - has_dep_objects: Whether this object has dependents
        - sys_depend: System-level dependency flag
        - loc_depend: Local dependency flag
        - cold_dep: Cold standby dependency flag
        - ignore_dep: Whether to ignore dependencies

        Path tracking:
        - good_paths_required: Minimum paths needed for operation
        - min_good_paths_req: Minimum across all phases
        - num_good_paths: Current count of good paths
        - num_active_paths: Current count of active paths

        Hierarchy:
        - parent_id: ID of parent hierarchy object
        - seq_num: Sequence number for array indexing
        - copied_from_id: ID of object this was copied from

        Analysis:
        - state_start_time: Time when current state began
        - uses_phasing: Whether phasing is enabled
        - comment: User comment
        - ao, do, r: Availability, Dependability, Reliability strings
    """

    id: int = 0
    name: str = "unnamed"
    active_status: ActiveStatusType = ActiveStatusType.Active

    x_position: float = 0.0
    y_position: float = 0.0

    connect_into_num: int = 0
    connect_out_of_num: int = 0
    e_connect_into_num: int = 0
    e_connect_out_of_num: int = 0

    connect_to_ids: list[int] = field(default_factory=list)
    connect_to_refs: list[str] = field(default_factory=list)

    dependency_num: int = 0
    sim_dependency_num: int = 0
    has_dep_objects: bool = False
    sys_depend: bool = False
    loc_depend: bool = False
    cold_dep: bool = False
    ignore_dep: bool = False
    dep_type: str = ""

    good_paths_required: int = 1
    min_good_paths_req: int = 1
    num_good_paths: int = 0
    num_active_paths: int = 0

    parent_id: int = 0
    seq_num: int = 0
    copied_from_id: int = 0

    state_start_time: float = 0.0
    uses_phasing: bool = False
    selected: bool = False

    comment: str = ""
    ao: str = ""
    do: str = ""
    r: str = ""

    def set_id(self, name: str, id_num: int) -> None:
        """Set the object's name and ID.

        Source: DObjects.mod line 77-78
        """
        self.name = name
        self.id = id_num

    def set_copied_from_id(self, copied_from: int) -> None:
        """Set the ID of the object this was copied from.

        Source: DObjects.mod line 79
        """
        self.copied_from_id = copied_from

    def set_selected(self, is_selected: bool) -> None:
        """Set the selection state.

        Source: DObjects.mod line 80
        """
        self.selected = is_selected

    def set_has_dep_objects(self, new_setting: bool) -> None:
        """Set whether this object has dependent objects.

        Source: DObjects.mod line 86
        """
        self.has_dep_objects = new_setting

    def reset_state_start(self) -> None:
        """Reset the state start time to current simulation time.

        Source: DObjects.mod line 87
        Note: In actual simulation, this would be set to SimTime
        """
        self.state_start_time = 0.0

    def set_cold_dep(self) -> None:
        """Set cold dependency flag.

        Source: DObjects.mod line 89
        """
        self.cold_dep = True

    def set_ignore_dep(self, ig_dep_status: bool) -> None:
        """Set whether to ignore dependencies.

        Source: DObjects.mod line 90
        """
        self.ignore_dep = ig_dep_status

    def set_dep(self, dep_num: int, d_type: str) -> None:
        """Set dependency number and type.

        Source: DObjects.mod lines 91-92
        """
        self.dependency_num = dep_num
        self.dep_type = d_type

    def set_parent_id(self, new_id: int) -> None:
        """Set the parent hierarchy ID.

        Source: DObjects.mod line 93
        """
        self.parent_id = new_id

    def set_e_connect_into_num(self, new_value: int) -> None:
        """Set the effective number of incoming connections.

        Source: DObjects.mod line 94
        """
        self.e_connect_into_num = new_value

    def set_e_connect_out_of_num(self, new_value: int) -> None:
        """Set the effective number of outgoing connections.

        Source: DObjects.mod line 95
        """
        self.e_connect_out_of_num = new_value

    def set_good_paths_required(self, new_value: int) -> None:
        """Set the number of good paths required.

        Source: DObjects.mod line 96
        """
        self.good_paths_required = new_value

    def set_uses_phasing(self, new_bool: bool) -> None:
        """Set whether phasing is used.

        Source: DObjects.mod line 97
        """
        self.uses_phasing = new_bool

    def set_comment(self, new_value: str) -> None:
        """Set the comment string.

        Source: DObjects.mod line 98
        """
        self.comment = new_value

    def set_sequence_num(self, new_value: int) -> None:
        """Set the sequence number for array indexing.

        Source: DObjects.mod line 102
        """
        self.seq_num = new_value

    def set_ao_do_r(self, new_ao: str, new_do: str, new_r: str) -> None:
        """Set availability, dependability, and reliability strings.

        Source: DObjects.mod line 104
        """
        self.ao = new_ao
        self.do = new_do
        self.r = new_r

    def inc_link(self, direction: str) -> None:
        """Increment link count in the specified direction.

        Source: DObjects.mod line 103

        Args:
            direction: One of 'INTO', 'OUTOF', 'MINUSINTO', 'MINUSOUTOF'
        """
        if direction == "INTO":
            self.connect_into_num += 1
        elif direction == "OUTOF":
            self.connect_out_of_num += 1
        elif direction == "MINUSINTO":
            self.connect_into_num -= 1
        elif direction == "MINUSOUTOF":
            self.connect_out_of_num -= 1

    def reset_connect_to_info(self) -> None:
        """Reset connection information arrays.

        Source: DObjects.mod line 99
        """
        self.connect_to_ids = []
        self.connect_to_refs = []

    def update_connect_to_info(self, new_link: int, new_element: int, con_t_ref: str) -> None:
        """Update connection information.

        Source: DObjects.mod lines 100-101
        """
        self.connect_to_ids.append(new_element)
        self.connect_to_refs.append(con_t_ref)

    def back_flow_dependencies(self, change_type: NodeStatusType) -> None:
        """Propagate state changes backward through dependency network.

        Source: DObjects.mod line 85

        This is a placeholder - actual implementation requires access to
        the dependency groups and simulation context.
        """
        pass

    def check_for_deps(self) -> None:
        """Check for dependencies.

        Source: DObjects.mod line 88
        """
        pass
