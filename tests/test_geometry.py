from dataclasses import replace

import pytest

from deployment_station.assembly import part_definitions, printable_parts
from deployment_station.components import build_reference_model, mac_reference, router_connector_clearances, router_source_kind
from deployment_station.coupons import fit_coupons
from deployment_station.geometry import bbox_dimensions, box_at, cylinder_axis
from deployment_station.handle import (
    leather_strap_external_thread,
    leather_strap_female_thread_cutter,
)
from deployment_station.mac_mount import (
    mac_cradle,
    mac_release_rail_datums,
    mac_vertical_retainer_centres,
    mac_vertical_retainer_lead_in,
)
from deployment_station.parameters import DEFAULT
from deployment_station.power_compartment import (
    power_compartment,
    power_compartment_cover,
    power_mount_fastener_positions,
)
from deployment_station.rear_panel import (
    ethernet_mount_positions,
    mac_extension_mount_positions,
    rear_panel,
    rf_bulkhead_d_cutout,
    router_bulkhead_positions,
)
from deployment_station.router_tray import (
    router_rear_retainer_screw_positions,
    router_support_pad_positions,
)
from deployment_station.shell import lower_shell, shell_seam_fastener_positions, upper_shell
from deployment_station.validation import (
    ASSEMBLY_INTERFERENCE_ALLOWLIST,
    _intersection_volume,
    _sampled_translation_clearance,
    apv_top_service_mount_check,
    cap_dovetail_engagement_check,
    c8_insert_mount_check,
    c8_terminal_passage_check,
    ethernet_inner_service_envelope_check,
    extension_mount_hole_checks,
    fastener_stack_checks,
    geometry_checks,
    handle_structural_mount_check,
    logo_magnet_mount_check,
    mac_base_pad_stack_check,
    mac_ac_corridor_packaging_check,
    mac_ac_gland_passage_check,
    mac_vertical_retention_check,
    power_cover_column_check,
    power_shell_mount_access_check,
    power_tie_bridge_floor_check,
    rear_sill_reinforcement_check,
    rear_io_label_check,
    router_connector_service_access_check,
    router_screw_retainer_check,
    router_bulkhead_geometry_check,
    router_bulkhead_label_check,
    router_support_stack_check,
    shell_seam_access_check,
    shell_exterior_profile_check,
    leather_strap_mount_check,
)


@pytest.fixture(scope="module")
def validation_parts():
    return printable_parts()


def test_required_printable_part_breakdown_exists():
    required = {
        "base",
        "mac_cradle",
        "lower_shell",
        "upper_shell",
        "router_tray",
        "router_rear_retainer_left",
        "router_rear_retainer_right",
        "power_compartment",
        "power_compartment_cover",
        "rear_panel",
        "upper_cap",
        "removable_handle",
        "leather_strap_screw",
        "logo_panel_left",
        "logo_panel_right",
        "logo_panel_blank_template",
        "logo_panel_example_embossed",
        "compliant_pad_template",
        "router_compliant_pad_template",
    }
    assert required <= set(part_definitions())


def test_all_parts_valid_and_fit_printer():
    for name, obj in printable_parts().items():
        assert obj.val().isValid(), name
        assert max(bbox_dimensions(obj)) <= DEFAULT.printer.build_x, name


def test_assembly_parts_are_connected_solids():
    parts = printable_parts()
    for name, definition in part_definitions().items():
        if definition.assembly_part:
            assert len(parts[name].solids().vals()) == 1, name


def test_all_required_coupons_exist_and_are_valid():
    coupons = fit_coupons()
    assert set(coupons) == {
        "coupon_c8_cutout",
        "coupon_insert_boss",
        "coupon_m4_seam_insert",
        "coupon_rear_panel_fit_v2",
        "coupon_logo_mount",
        "coupon_handle_mount",
        "coupon_leather_strap_thread",
        "coupon_wifi_dock_v2",
        "coupon_mac_button_recess",
        "coupon_router_rf_access",
        "coupon_rear_io_v1",
        "coupon_rear_io_mount_v2",
        "coupon_rear_io_mount_v3",
        "coupon_rear_io_mount_v4",
        "coupon_rear_io_mount_v5",
        "coupon_rear_io_mount_v6",
        "coupon_rear_io_mount_v7",
        "coupon_rf_bulkhead_v1",
        "coupon_rf_bulkhead_d_flat",
        "coupon_rf_bulkhead_d_flat_v2",
        "coupon_logo_magnet_v1",
        "coupon_logo_magnet_v2",
        "coupon_cap_dovetail_v1",
        "coupon_cap_dovetail_v2",
    }
    assert all(obj.val().isValid() for obj in coupons.values())


def test_rf_bulkhead_geometry_rejects_the_previous_looser_flat():
    p = DEFAULT
    panel = rear_panel(p)
    wall = p.enclosure.rear_panel_thickness
    inner_y = p.enclosure.depth / 2.0 - wall
    for x, z in router_bulkhead_positions(p):
        # The reference Ø6.35 shank can shift slightly towards the arc while
        # its 2.675 mm flat offset clears the tighter panel stop.
        shank_z = z + 0.05
        shank = rf_bulkhead_d_cutout(6.35, 2.675, x, shank_z, inner_y - 1.0, wall + 2.0)
        assert _intersection_volume(shank, panel) == pytest.approx(0.0, abs=1e-5)
        turned = shank.rotate((x, 0, shank_z), (x, 1, shank_z), 90)
        assert _intersection_volume(turned, panel) > 0.4

    x, z = router_bulkhead_positions(p)[-1]
    looser_bore = rf_bulkhead_d_cutout(6.60, 2.70, x, z, inner_y - 1.0, wall + 2.0)
    assert router_bulkhead_geometry_check(p, panel.cut(looser_bore)).status == "FAIL"


def test_v4_fit_coupons_match_the_release_trial_layout():
    coupons = fit_coupons()
    assert bbox_dimensions(coupons["coupon_rear_io_v1"]) == pytest.approx((180.0, 3.2, 45.0), abs=0.01)
    assert bbox_dimensions(coupons["coupon_rear_io_mount_v2"]) == pytest.approx((180.0, 31.2, 50.0), abs=0.01)
    assert bbox_dimensions(coupons["coupon_rear_io_mount_v3"]) == pytest.approx((180.0, 31.2, 50.0), abs=0.01)
    assert bbox_dimensions(coupons["coupon_rear_io_mount_v4"]) == pytest.approx((180.0, 31.2, 50.0), abs=0.01)
    assert bbox_dimensions(coupons["coupon_rear_io_mount_v5"]) == pytest.approx((180.0, 31.2, 50.0), abs=0.01)
    assert bbox_dimensions(coupons["coupon_rear_io_mount_v6"]) == pytest.approx((180.0, 16.2, 50.0), abs=0.01)
    assert bbox_dimensions(coupons["coupon_rear_io_mount_v7"]) == pytest.approx((180.0, 16.2, 50.0), abs=0.01)
    assert bbox_dimensions(coupons["coupon_rf_bulkhead_v1"]) == pytest.approx((78.0, 3.2, 50.0), abs=0.01)
    assert len(coupons["coupon_logo_magnet_v1"].solids().vals()) == 2
    assert len(coupons["coupon_logo_magnet_v2"].solids().vals()) == 2
    assert len(coupons["coupon_cap_dovetail_v1"].solids().vals()) == 6
    assert len(coupons["coupon_cap_dovetail_v2"].solids().vals()) == 6


def test_rear_io_v7_usb_pocket_has_full_sharp_corner_envelope():
    coupons = fit_coupons()
    v6 = coupons["coupon_rear_io_mount_v6"].val()
    v7 = coupons["coupon_rear_io_mount_v7"].val()
    usb_x = 22.5
    boss_face_y = DEFAULT.prototype_v4.rear_panel_thickness + DEFAULT.prototype_v4.usbc_board_standoff_selected

    # Near the specified rectangular corner V6 still contains material due to
    # its rounded pocket; V7 must be empty over the full 14 x 6.5 x 2.5 mm.
    corner_point = (usb_x + 6.8, boss_face_y - 1.0, 25.0 + 3.1)
    assert v6.isInside(corner_point)
    assert not v7.isInside(corner_point)

    # Immediately outside each selected limit, supporting material remains.
    assert v7.isInside((usb_x + 7.1, boss_face_y - 1.0, 25.0))
    assert v7.isInside((usb_x, boss_face_y - 2.6, 25.0 + 3.1))
    assert v7.isInside((usb_x, boss_face_y - 1.0, 25.0 + 3.3))


def test_official_router_step_and_connector_count():
    assert router_source_kind() == "official_teltonika_step"
    clearances = router_connector_clearances()
    assert len([name for name in clearances if name.startswith("cellular")]) == 4
    assert len([name for name in clearances if name.startswith("wifi")]) == 2
    assert len([name for name in clearances if name.startswith("router_rj45")]) == 2


def test_router_rear_retention_uses_two_screw_mounted_parts():
    assert len(router_rear_retainer_screw_positions(DEFAULT)) == 2
    parts = printable_parts()
    assert parts["router_rear_retainer_left"].val().isValid()
    assert parts["router_rear_retainer_right"].val().isValid()
    assert len(parts["router_rear_retainer_left"].solids().vals()) == 1
    assert len(parts["router_rear_retainer_right"].solids().vals()) == 1
    result = router_screw_retainer_check(DEFAULT, parts)
    assert result.status == "PASS", result.detail


def test_collision_check_detects_shallow_broad_intersection():
    first = box_at(20.0, 20.0, 1.0, (0.0, 0.0, 0.0))
    second = box_at(20.0, 20.0, 1.0, (0.0, 0.0, 0.995))
    assert _intersection_volume(first, second) == pytest.approx(2.0, abs=1e-5)


def test_sampled_translation_clearance_detects_an_intermediate_obstacle():
    moving = {"moving": box_at(2.0, 2.0, 2.0, (0.0, 0.0, 0.0))}
    stationary = {"obstacle": box_at(2.0, 2.0, 2.0, (0.0, 5.0, 0.0))}

    clear = _sampled_translation_clearance(
        "clear motion",
        moving,
        stationary,
        ((0.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
        "+Y",
    )
    blocked = _sampled_translation_clearance(
        "blocked motion",
        moving,
        stationary,
        ((0.0, 4.0, 0.0),),
        "+Y",
    )

    assert clear.status == "PASS"
    assert blocked.status == "FAIL"
    assert "moving/obstacle" in blocked.detail


def test_screw_mounted_parts_require_no_interference_allowance():
    assert ASSEMBLY_INTERFERENCE_ALLOWLIST == {}


def test_c8_terminal_tunnel_opens_into_main_compartment():
    compartment = power_compartment()
    checks = (
        c8_terminal_passage_check(DEFAULT, compartment),
        c8_insert_mount_check(DEFAULT, compartment),
    )
    assert all(result.status == "PASS" for result in checks), "\n".join(
        f"{result.name}: {result.detail}" for result in checks
    )


def test_power_compartment_has_sealed_ties_top_service_mounts_and_cover_columns():
    compartment = power_compartment()
    cover = power_compartment_cover()
    checks = (
        power_tie_bridge_floor_check(DEFAULT, compartment),
        mac_ac_gland_passage_check(DEFAULT, compartment),
        apv_top_service_mount_check(DEFAULT, compartment),
        power_shell_mount_access_check(DEFAULT, compartment),
        power_cover_column_check(DEFAULT, compartment, cover),
    )
    assert all(result.status == "PASS" for result in checks), "\n".join(
        f"{result.name}: {result.detail}" for result in checks
    )


def test_power_compartment_shell_mount_check_rejects_a_refilled_floor_hole():
    compartment = power_compartment()
    x, y = power_mount_fastener_positions(DEFAULT)[0]
    plug = cylinder_axis(
        DEFAULT.fasteners.m3_clearance_diameter / 2.0,
        DEFAULT.power.bottom + 0.4,
        (x, y, DEFAULT.power.bottom_z - 0.2),
        (0, 0, 1),
    )
    assert power_shell_mount_access_check(DEFAULT, compartment.union(plug)).status == "FAIL"


def test_mac_ac_reserved_corridor_is_continuous_but_not_a_release_claim():
    parts = {"mac_cradle": mac_cradle(), "lower_shell": lower_shell()}
    model = build_reference_model()
    result = mac_ac_corridor_packaging_check(DEFAULT, parts, model)
    assert result.status == "PASS", result.detail
    assert "packaging envelope" in result.detail


def test_mac_cradle_has_clear_positive_vertical_retention():
    cradle = mac_cradle()
    result = mac_vertical_retention_check(DEFAULT, cradle, mac_reference(), lower_shell())
    assert result.status == "PASS", result.detail

    # Removing all material above the Mac recreates the former unretained
    # condition.  This guards against a clearance-only test becoming tautological.
    mac_top_z = DEFAULT.components.mac_support_plane_z + DEFAULT.components.mac_retained_body_height
    top_cut = box_at(180.0, 180.0, 20.0, (0.0, DEFAULT.components.mac_center_y, mac_top_z + 10.0))
    assert mac_vertical_retention_check(DEFAULT, cradle.cut(top_cut), mac_reference()).status == "FAIL"

    flat_hooks = cradle
    for side, _stem_x, clip_y in mac_vertical_retainer_centres(DEFAULT):
        flat_hooks = flat_hooks.union(mac_vertical_retainer_lead_in(DEFAULT, side, clip_y))
    assert mac_vertical_retention_check(DEFAULT, flat_hooks, mac_reference()).status == "FAIL"

    retention = DEFAULT.mac_retention
    release_bridge_depth = max(retention.y_offsets) - min(retention.y_offsets) - retention.clip_depth - 1.0
    unlinked_releases = cradle
    for _side, rail_x, rail_y, rail_width, _rail_depth, rail_bottom_z in mac_release_rail_datums(DEFAULT):
        bridge_cut = box_at(
            rail_width + 0.4,
            release_bridge_depth,
            retention.release_rail_height + 0.4,
            (rail_x, rail_y, rail_bottom_z + retention.release_rail_height / 2.0),
        )
        unlinked_releases = unlinked_releases.cut(bridge_cut)
    assert mac_vertical_retention_check(DEFAULT, unlinked_releases, mac_reference()).status == "FAIL"


def test_handle_mount_check_is_not_satisfied_by_two_unmated_solids():
    disconnected_interface = {
        "removable_handle": box_at(128.0, 20.0, 18.0, (0.0, 0.0, 340.0)),
        "upper_cap": box_at(165.0, 165.0, 12.0, (0.0, 0.0, 274.0)),
    }
    assert all(len(part.solids().vals()) == 1 for part in disconnected_interface.values())
    assert handle_structural_mount_check(DEFAULT, disconnected_interface).status == "FAIL"


def test_six_hidden_shell_seam_screws_have_head_and_driver_access(validation_parts):
    assert len(shell_seam_fastener_positions(DEFAULT)) == 6
    result = shell_seam_access_check(DEFAULT, validation_parts)
    assert result.status == "PASS", result.detail

    x, y = shell_seam_fastener_positions(DEFAULT)[0]
    blocked_driver = cylinder_axis(2.0, 8.0, (x, y, 150.0), (0, 0, 1))
    damaged = dict(validation_parts)
    damaged["upper_shell"] = validation_parts["upper_shell"].union(blocked_driver)
    assert shell_seam_access_check(DEFAULT, damaged).status == "FAIL"


def test_lower_shell_rear_sill_is_tied_to_internal_angle_beam(validation_parts):
    result = rear_sill_reinforcement_check(DEFAULT, validation_parts["lower_shell"])
    assert result.status == "PASS", result.detail


def test_shell_reinforcements_stay_inside_rounded_exterior():
    result = shell_exterior_profile_check(DEFAULT, lower_shell(), upper_shell())
    assert result.status == "PASS", result.detail


def test_logo_magnet_check_rejects_a_blocked_panel_pocket(validation_parts):
    assert logo_magnet_mount_check(DEFAULT, validation_parts).status == "PASS"
    panel = validation_parts["logo_panel_right"]
    blocked = cylinder_axis(
        DEFAULT.prototype_v4.magnet_diameter / 2.0,
        DEFAULT.prototype_v4.panel_magnet_thickness,
        (
            DEFAULT.enclosure.width / 2.0 + 0.1,
            -DEFAULT.logo.fastener_offset_y,
            DEFAULT.logo.center_z,
        ),
        (-1.0, 0.0, 0.0),
    )
    damaged = dict(validation_parts)
    damaged["logo_panel_right"] = panel.union(blocked)
    assert logo_magnet_mount_check(DEFAULT, damaged).status == "FAIL"


def test_new_cap_and_bulkhead_interfaces_validate(validation_parts):
    cap_result = cap_dovetail_engagement_check(DEFAULT, validation_parts)
    rf_result = router_bulkhead_geometry_check(DEFAULT, validation_parts["rear_panel"])
    label_result = router_bulkhead_label_check(DEFAULT, validation_parts["rear_panel"])
    assert cap_result.status == "PASS", cap_result.detail
    assert rf_result.status == "PASS", rf_result.detail
    assert label_result.status == "PASS", label_result.detail
    assert rear_io_label_check(DEFAULT, validation_parts["rear_panel"]).status == "PASS"
    assert router_connector_service_access_check(DEFAULT, validation_parts).status == "PASS"
    assert leather_strap_mount_check(DEFAULT, validation_parts).status == "PASS"


def test_tr18x4_male_thread_is_fully_contained_by_female_groove():
    """The selected FDM allowances must leave no modeled thread collision."""

    strap = DEFAULT.leather_strap
    male = leather_strap_external_thread(DEFAULT)
    female_void = leather_strap_female_thread_cutter(strap.thread_engagement, DEFAULT)
    contained_volume = male.intersect(female_void).val().Volume()
    assert male.val().isValid()
    assert female_void.val().isValid()
    assert len(male.solids().vals()) == 1
    assert len(female_void.solids().vals()) == 1
    assert abs(male.val().Volume() - contained_volume) <= 1e-3


def test_external_ethernet_measured_body_plug_and_bend_are_clear(validation_parts):
    result = ethernet_inner_service_envelope_check(
        DEFAULT,
        validation_parts,
        build_reference_model(DEFAULT),
    )
    assert result.status == "PASS", result.detail


def test_sampled_motion_check_detects_an_intermediate_obstruction():
    moving = {"service_part": box_at(2.0, 2.0, 2.0, (0.0, 0.0, 0.0))}
    stationary = {"obstacle": box_at(2.0, 2.0, 2.0, (0.0, 5.0, 0.0))}
    result = _sampled_translation_clearance(
        "regression motion",
        moving,
        stationary,
        ((0.0, 0.0, 0.0), (0.0, 5.0, 0.0), (0.0, 10.0, 0.0)),
        "+Y regression",
    )
    assert result.status == "FAIL"
    assert "service_part/obstacle" in result.detail


def test_fastener_stack_checks_cover_all_screw_families_and_reject_wrong_lengths(validation_parts):
    results = fastener_stack_checks(DEFAULT, validation_parts)
    assert all(result.status == "PASS" for result in results), "\n".join(
        f"{result.name}: {result.detail}" for result in results
    )
    assert {result.name for result in results} == {
        "fastener stack: removable base M3x14",
        "fastener stack: Mac cradle M3x10",
        "fastener stack: router tray M3x6",
        "fastener stack: underside-mounted handle M3x14",
        "fastener stack: hidden sliding-cap lock M4x10",
        "fastener stack: structural shell seam M4x18",
        "fastener stack: power-compartment cover M3x8",
    }

    wrong_fasteners = replace(
        DEFAULT.fasteners,
        base_screw="M3x8",
        base_screw_length=8.0,
        cradle_screw="M3x8",
        cradle_screw_length=8.0,
        router_tray_screw="M3x8",
        router_tray_screw_length=8.0,
        handle_screw="M3x8",
        handle_screw_length=8.0,
        cap_lock_screw="M4x8",
        cap_lock_screw_length=8.0,
        structural_screw="M4x12",
        structural_screw_length=12.0,
    )
    wrong_results = {
        result.name: result.status
        for result in fastener_stack_checks(replace(DEFAULT, fasteners=wrong_fasteners), validation_parts)
    }
    assert wrong_results["fastener stack: removable base M3x14"] == "FAIL"
    assert wrong_results["fastener stack: Mac cradle M3x10"] == "FAIL"
    assert wrong_results["fastener stack: router tray M3x6"] == "FAIL"
    assert wrong_results["fastener stack: underside-mounted handle M3x14"] == "FAIL"
    assert wrong_results["fastener stack: hidden sliding-cap lock M4x10"] == "FAIL"
    assert wrong_results["fastener stack: structural shell seam M4x18"] == "FAIL"
    assert wrong_results["fastener stack: power-compartment cover M3x8"] == "PASS"


def test_pad_support_and_extension_mount_witnesses_reject_missing_geometry(validation_parts):
    mac_pad = mac_base_pad_stack_check(
        DEFAULT,
        validation_parts["mac_cradle"],
        validation_parts["compliant_pad_template"],
    )
    router_support = router_support_stack_check(
        DEFAULT,
        validation_parts["router_tray"],
        validation_parts["router_compliant_pad_template"],
    )
    extension_mounts = extension_mount_hole_checks(
        DEFAULT,
        validation_parts["rear_panel"],
    )
    assert mac_pad.status == "PASS", mac_pad.detail
    assert router_support.status == "PASS", router_support.detail
    assert all(result.status == "PASS" for result in extension_mounts), "\n".join(
        f"{result.name}: {result.detail}" for result in extension_mounts
    )

    shallow_pad = replace(DEFAULT.mac_retention, base_pad_thickness=1.0)
    assert mac_base_pad_stack_check(
        replace(DEFAULT, mac_retention=shallow_pad),
        validation_parts["mac_cradle"],
        validation_parts["compliant_pad_template"],
    ).status == "FAIL"

    support_x, support_y = router_support_pad_positions(DEFAULT)[0]
    removed_land = box_at(
        DEFAULT.components.router_pad_width,
        DEFAULT.components.router_pad_depth,
        2.0,
        (support_x, support_y, DEFAULT.components.router_tray_z + 4.0),
    )
    damaged_tray = validation_parts["router_tray"].cut(removed_land)
    assert router_support_stack_check(
        DEFAULT,
        damaged_tray,
        validation_parts["router_compliant_pad_template"],
    ).status == "FAIL"

    mount_x, mount_z = ethernet_mount_positions(DEFAULT)[0]
    panel_y0 = DEFAULT.enclosure.depth / 2.0 - DEFAULT.enclosure.rear_panel_thickness
    blocked_axis = cylinder_axis(
        DEFAULT.fasteners.m3_clearance_diameter / 2.0 - 0.1,
        DEFAULT.enclosure.rear_panel_thickness + 0.2,
        (mount_x, panel_y0 - 0.1, mount_z),
        (0.0, 1.0, 0.0),
    )
    blocked_panel = validation_parts["rear_panel"].union(blocked_axis)
    assert extension_mount_hole_checks(
        DEFAULT,
        blocked_panel,
    )[0].status == "FAIL"


def test_full_geometry_validation_has_no_failures():
    results = geometry_checks()
    result_names = {result.name for result in results}
    installed_count = sum(definition.assembly_part for definition in part_definitions().values())
    pairwise_results = [result for result in results if result.name.startswith("assembly interference: ")]
    assert len(pairwise_results) == installed_count * (installed_count - 1) // 2
    assert "Mac power-button continuous swept path" in result_names
    assert "handle four-screw reinforced mounting stack" in result_names
    assert "six-M4 hidden structural shell seam access" in result_names
    assert "rear-panel lower sill angle-beam reinforcement" in result_names
    assert "logo panels concealed magnet retention geometry" in result_names
    assert "top-cap selected dovetail engagement" in result_names
    assert "four 5G plus two upper Wi-Fi RF bulkhead interfaces" in result_names
    assert "rear RF connector engraving labels" in result_names
    assert "C8 terminal tunnel/main-compartment passage" in result_names
    assert "C8 dual M3 insert mounts" in result_names
    assert "external Ethernet measured body/plug/bend clearance" in result_names
    assert "shell rounded-exterior containment" in result_names
    assert "sealed-floor raised power tie bridges" in result_names
    assert "Mac AC nominal gland aperture" in result_names
    assert "APV top-service blind insert mounts" in result_names
    assert "power-compartment four-screw shell-mount access" in result_names
    assert "power-cover wall-tied upper insert bosses" in result_names
    assert "Mac AC reserved corridor continuity" in result_names
    assert "mains/SELV modeled keep-out non-overlap" in result_names
    assert "Mac AC branch hardware, protected conduit/restraint, and qualified separation proof" in result_names
    assert "APV lead bends and internal branch-hardware packaging" in result_names
    assert "Mac positive-Z clip retention" in result_names
    assert "Mac vertical-retainer pad/preload, release-force, and shake-cycle test" in result_names
    assert {
        "Mac three-pad pocket/support-plane stack",
        "RUTM30 four-pad support/counterbore stack",
        "fastener stack: removable base M3x14",
        "fastener stack: Mac cradle M3x10",
        "fastener stack: router tray M3x6",
        "fastener stack: underside-mounted handle M3x14",
        "fastener stack: hidden sliding-cap lock M4x10",
        "fastener stack: structural shell seam M4x18",
        "fastener stack: power-compartment cover M3x8",
        "accepted external-Ethernet two-fastener flange holes",
        "accepted HDMI top-down blind M3 mounts",
        "accepted dual USB-C rear-mounted blind bosses",
        "rear panel sampled +Y service sweep",
        "Mac+cradle sampled downward service sweep",
        "RUTM30 sampled rearward service sweep (screw retainers removed)",
        "four 5G plus two upper Wi-Fi RF bulkhead interfaces",
        "rear RF connector engraving labels",
        "as-built cable/forbidden-geometry routing and bend mock-up",
        "physical RF plug/finger/tool access",
        "local minimum-wall scan of all generated geometry",
    } <= result_names
    assert "Mac three-pad pocket/support-plane stack" in result_names
    assert "RUTM30 four-pad support/counterbore stack" in result_names
    assert "RUTM30 rigid two-screw adjustable rear retention" in result_names
    assert {
        "fastener stack: removable base M3x14",
        "fastener stack: Mac cradle M3x10",
        "fastener stack: router tray M3x6",
        "fastener stack: underside-mounted handle M3x14",
        "fastener stack: hidden sliding-cap lock M4x10",
        "fastener stack: structural shell seam M4x18",
        "fastener stack: power-compartment cover M3x8",
    } <= result_names
    assert {
        "accepted external-Ethernet two-fastener flange holes",
        "accepted HDMI top-down blind M3 mounts",
        "accepted dual USB-C rear-mounted blind bosses",
    } <= result_names
    assert "rear panel sampled +Y service sweep" in result_names
    assert "Mac+cradle sampled downward service sweep" in result_names
    assert "RUTM30 sampled rearward service sweep (screw retainers removed)" in result_names
    assert "four 5G plus two upper Wi-Fi RF bulkhead interfaces" in result_names
    assert "rear RF connector engraving labels" in result_names
    assert "physical RF plug/finger/tool access" in result_names
    assert "local minimum-wall scan of all generated geometry" in result_names
    assert "as-built cable/forbidden-geometry routing and bend mock-up" in result_names
    assert {
        "equipment/mount interference: mac_mini_m4 / mac_cradle",
        "equipment/mount interference: rutm30 / router_tray",
        "equipment/mount interference: apv_35_36 / power_compartment",
        "equipment/mount interference: apv_35_36 / power_compartment_cover",
    } <= result_names
    pending_names = {result.name for result in results if result.status == "PENDING"}
    assert {
        "physical RF plug/finger/tool access",
        "local minimum-wall scan of all generated geometry",
        "as-built cable/forbidden-geometry routing and bend mock-up",
    } <= pending_names
    failures = [result for result in results if result.status == "FAIL"]
    assert failures == [], "\n".join(f"{item.name}: {item.detail}" for item in failures)
