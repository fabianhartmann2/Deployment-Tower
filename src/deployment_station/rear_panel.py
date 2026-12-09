"""Single removable rear service panel with all external interfaces."""

from __future__ import annotations

import cadquery as cq

from .geometry import box_at, cylinder_axis, rounded_panel_xz, rounded_rect_prism
from .parameters import DEFAULT, StationParameters


def _rounded_cutout_xz(
    width: float,
    height: float,
    radius: float,
    x: float,
    z: float,
    y0: float,
    depth: float,
) -> cq.Workplane:
    return rounded_panel_xz(width, height, depth, radius, y0, x, z, 1)


def mac_extension_mount_positions(
    p: StationParameters = DEFAULT,
) -> tuple[tuple[float, float], ...]:
    """Four blind USB-C boss axes for the two accepted identical adapters."""

    i = p.interfaces
    half_pitch = p.prototype_v4.usbc_mount_pitch / 2.0
    return tuple(
        (x + dx, z)
        for x, z in (
            (i.usbc_position_x, i.usbc_position_z),
            (i.usbc_second_position_x, i.usbc_second_position_z),
        )
        for dx in (-half_pitch, half_pitch)
    )


def ethernet_mount_positions(p: StationParameters = DEFAULT) -> tuple[tuple[float, float], ...]:
    i = p.interfaces
    v = p.prototype_v4
    return tuple(
        (i.ethernet_position_x + dx, i.ethernet_position_z + v.ethernet_mount_z_offset_selected)
        for dx in (-v.ethernet_mount_pitch / 2.0, v.ethernet_mount_pitch / 2.0)
    )


def hdmi_mount_positions(p: StationParameters = DEFAULT) -> tuple[tuple[float, float, float], ...]:
    """Top-down M3 insert axes in the accepted 13 mm HDMI shelf."""

    e = p.enclosure
    i = p.interfaces
    v = p.prototype_v4
    shelf_top = i.hdmi_position_z - (
        v.hdmi_connector_top_above_board - v.hdmi_cutout_height / 2.0
    ) - v.hdmi_shelf_drop_selected
    y = e.depth / 2.0 - v.hdmi_mount_axis_setback_selected
    return tuple((i.hdmi_position_x + dx, y, shelf_top) for dx in (-v.hdmi_mount_pitch / 2.0, v.hdmi_mount_pitch / 2.0))


def router_bulkhead_positions(p: StationParameters = DEFAULT) -> tuple[tuple[float, float], ...]:
    """Four lower 5G positions followed by two upper Wi-Fi positions."""

    i = p.interfaces
    cellular = tuple(
        ((index - 1.5) * i.router_bulkhead_pitch + i.router_interface_center_x, i.router_bulkhead_z)
        for index in range(4)
    )
    wifi = (
        (cellular[0][0], i.router_wifi_bulkhead_z),
        (cellular[-1][0], i.router_wifi_bulkhead_z),
    )
    return cellular + wifi


def router_bulkhead_labels(p: StationParameters = DEFAULT) -> tuple[tuple[str, float, float], ...]:
    """Rear-view-readable engraved labels for the six antenna bulkheads."""

    positions = router_bulkhead_positions(p)
    lower_label_z = p.interfaces.router_bulkhead_z - 12.5
    upper_label_z = p.interfaces.router_wifi_bulkhead_z + 11.5
    # Number 1..4 from left to right in the user's outside rear view.  That
    # visible direction is global +X to -X, hence the reversed position tuple.
    cellular = tuple(
        (f"5G {index}", x, lower_label_z)
        for index, (x, _z) in enumerate(reversed(positions[:4]), start=1)
    )
    wifi = tuple(("Wi-Fi", x, upper_label_z) for x, _z in reversed(positions[4:]))
    return cellular + wifi


def _rear_panel_engraving(
    text: str,
    x: float,
    z: float,
    p: StationParameters,
    height: float | None = None,
) -> cq.Workplane:
    """Create text readable from outside while looking directly at the rear."""

    e = p.enclosure
    i = p.interfaces
    # From the rear, screen-right is station -X.  Reversing the local text X
    # axis keeps the glyphs readable to an observer standing behind the unit.
    plane = cq.Plane(
        origin=(x, e.depth / 2.0 - i.router_bulkhead_label_depth, z),
        xDir=(-1.0, 0.0, 0.0),
        normal=(0.0, 1.0, 0.0),
    )
    return cq.Workplane(plane).text(
        text,
        i.router_bulkhead_label_height if height is None else height,
        i.router_bulkhead_label_depth + 0.2,
        halign="center",
        valign="center",
        font="Arial",
    )


def router_bulkhead_label_engravings(
    p: StationParameters = DEFAULT,
) -> tuple[cq.Workplane, ...]:
    """Return the six production label cutting solids."""

    return tuple(
        _rear_panel_engraving(label, x, z, p)
        for label, x, z in router_bulkhead_labels(p)
    )


def rf_bulkhead_d_cutout(
    diameter: float,
    flat_offset: float,
    x: float,
    z: float,
    start_y: float,
    depth: float,
) -> cq.Workplane:
    """SMA D-hole cutter with a single flat below the connector centreline."""

    radius = diameter / 2.0
    if not 0.0 < flat_offset < radius:
        raise ValueError("SMA flat must be below the axis and inside the circular profile")
    bore = cylinder_axis(radius, depth, (x, start_y, z), (0, 1, 0))
    clip_height = radius + flat_offset + 1.0
    clip = box_at(
        diameter + 2.0, depth + 2.0, clip_height,
        (x, start_y + depth / 2.0, z - flat_offset + clip_height / 2.0),
    )
    return bore.intersect(clip)


def _cut_rf_bulkhead(
    panel: cq.Workplane,
    x: float,
    z: float,
    inner_y: float,
    flat_offset: float,
    p: StationParameters,
) -> cq.Workplane:
    """Keep the D-flat through the clamping land and recess the inner face."""

    thickness = p.enclosure.rear_panel_thickness
    v = p.prototype_v4
    rebate = cylinder_axis(
        6.0, thickness - v.rf_bulkhead_wall_selected + 0.1,
        (x, inner_y - 0.1, z), (0, 1, 0),
    )
    hole = rf_bulkhead_d_cutout(
        v.rf_bulkhead_hole_selected, flat_offset, x, z, inner_y - 1.0, thickness + 2.0,
    )
    return panel.cut(rebate).cut(hole)


def rear_io_labels(p: StationParameters = DEFAULT) -> tuple[tuple[str, float, float], ...]:
    """Rear-view-readable labels for the user-accessible data connectors."""

    i = p.interfaces
    return (
        ("USB 1", i.usbc_position_x, i.usbc_position_z - 7.5),
        ("USB 2", i.usbc_second_position_x, i.usbc_second_position_z - 7.5),
        ("LAN / WAN", i.ethernet_position_x, i.ethernet_position_z - 14.0),
        ("HDMI", i.hdmi_position_x, i.hdmi_position_z - 10.5),
    )


def rear_io_label_engravings(
    p: StationParameters = DEFAULT,
) -> tuple[cq.Workplane, ...]:
    return tuple(
        _rear_panel_engraving(label, x, z, p, p.interfaces.rear_io_label_height)
        for label, x, z in rear_io_labels(p)
    )


def rear_panel(p: StationParameters = DEFAULT) -> cq.Workplane:
    e = p.enclosure
    i = p.interfaces
    f = p.fasteners
    y0 = e.depth / 2.0 - e.rear_panel_thickness
    center_z = (e.rear_opening_bottom + e.rear_opening_top) / 2.0
    part = rounded_panel_xz(
        e.rear_panel_width,
        e.rear_panel_height,
        e.rear_panel_thickness,
        e.rear_panel_corner_radius,
        y0,
        0.0,
        center_z,
        1,
    )
    cut_y = y0 - 1.0
    cut_d = e.rear_panel_thickness + 2.0

    # Accepted rear-I/O geometry: one Ethernet flange, one horizontal top-down HDMI
    # board, and two identical inside-mounted USB-C boards.  Only connector
    # mouths and the Ethernet flange screws penetrate the cosmetic panel.
    v = p.prototype_v4
    ethernet = _rounded_cutout_xz(
        v.ethernet_cutout_width + 2.0 * v.cutout_allowance,
        v.ethernet_cutout_height + 2.0 * v.cutout_allowance,
        1.2,
        i.ethernet_position_x,
        i.ethernet_position_z,
        cut_y,
        cut_d,
    )
    part = part.cut(ethernet)
    for x, z in ethernet_mount_positions(p):
        part = part.cut(
            cylinder_axis(
                (v.ethernet_mount_hole_diameter + v.mounting_hole_allowance) / 2.0,
                cut_d,
                (x, cut_y, z),
                (0, 1, 0),
            )
        )

    hdmi = _rounded_cutout_xz(
        i.hdmi_cutout_width,
        i.hdmi_cutout_height,
        1.5,
        i.hdmi_position_x,
        i.hdmi_position_z,
        cut_y,
        cut_d,
    )
    part = part.cut(hdmi)
    shelf_top = hdmi_mount_positions(p)[0][2]
    shelf_depth = v.hdmi_shelf_depth_selected
    hdmi_shelf = box_at(
        41.5,
        shelf_depth,
        7.0,
        (i.hdmi_position_x, y0 - shelf_depth / 2.0, shelf_top - 3.5),
    )
    part = part.union(hdmi_shelf)
    for x, y, z in hdmi_mount_positions(p):
        part = part.cut(
            cylinder_axis(
                f.m3_insert_hole_diameter / 2.0,
                f.insert_depth + 0.2,
                (x, y, z + 0.01),
                (0, 0, -1),
            )
        )

    usb_boss_face_y = y0 - v.usbc_board_standoff_selected
    for usb_x, usb_z in (
        (i.usbc_position_x, i.usbc_position_z),
        (i.usbc_second_position_x, i.usbc_second_position_z),
    ):
        bridge = box_at(
            v.usbc_mount_bridge_width,
            v.usbc_board_standoff_selected,
            v.usbc_mount_bridge_height,
            (usb_x, y0 - v.usbc_board_standoff_selected / 2.0, usb_z),
        )
        part = part.union(bridge)
        connector_tunnel = _rounded_cutout_xz(
            i.usbc_cutout_width,
            i.usbc_cutout_height,
            i.usbc_cutout_height / 2.0 - 0.1,
            usb_x,
            usb_z,
            usb_boss_face_y - 1.0,
            e.depth / 2.0 - usb_boss_face_y + 2.0,
        )
        part = part.cut(connector_tunnel)
        for dx in (-v.usbc_mount_pitch / 2.0, v.usbc_mount_pitch / 2.0):
            boss_x = usb_x + dx
            boss = cylinder_axis(
                f.m3_boss_diameter / 2.0,
                v.usbc_board_standoff_selected,
                (boss_x, usb_boss_face_y, usb_z),
                (0, 1, 0),
            )
            insert = cylinder_axis(
                f.m3_insert_hole_diameter / 2.0,
                f.insert_depth + 0.2,
                (boss_x, usb_boss_face_y - 0.01, usb_z),
                (0, 1, 0),
            )
            part = part.union(boss).cut(insert)
        reinforcement_pocket = box_at(
            v.usbc_reinforcement_pocket_width_selected,
            v.usbc_reinforcement_pocket_depth_selected + 0.2,
            v.usbc_reinforcement_pocket_height_selected,
            (
                usb_x,
                usb_boss_face_y + (v.usbc_reinforcement_pocket_depth_selected - 0.2) / 2.0,
                usb_z,
            ),
        )
        part = part.cut(reinforcement_pocket)

    for engraving in rear_io_label_engravings(p):
        part = part.cut(engraving)

    # Four cellular SMA bulkheads form the lower row; two Wi-Fi RP-SMA
    # bulkheads sit directly above positions 1 and 4.  An inside Ø12 rebate
    # leaves the physically selected 2.0 mm exterior clamping land.
    for x, z in router_bulkhead_positions(p):
        part = _cut_rf_bulkhead(part, x, z, y0, v.rf_bulkhead_flat_offset, p)
    for engraving in router_bulkhead_label_engravings(p):
        part = part.cut(engraving)

    # Clearance around the *fixed* C8 island, which belongs to the closed power
    # compartment.  Rear-panel removal therefore does not move or uncover live
    # terminals.
    c8_island = _rounded_cutout_xz(42.7, 28.7, 4.35, i.c8_position_x, i.c8_position_z, cut_y, cut_d)
    part = part.cut(c8_island)

    # Open lower-edge notch completes the external finger path to the underside
    # Mac power button without lifting or tilting the enclosure.
    c = p.components
    bx = c.mac_button_x_side * (c.mac_width / 2.0 - c.mac_button_edge_offset_x)
    button_notch = _rounded_cutout_xz(i.finger_well_width + 1.0, 22.0, 4.0, bx, 20.0, cut_y, cut_d)
    part = part.cut(button_notch)

    # Passive high-level exhaust slots.  The APV remains in its closed inner box;
    # these slots ventilate the general upper equipment zone.
    for x in (-42.0, -28.0, -14.0, 0.0, 14.0, 28.0, 42.0):
        slot = _rounded_cutout_xz(5.0, 22.0, 2.0, x, 226.0, cut_y, cut_d)
        part = part.cut(slot)

    for z in i.rear_panel_screw_z:
        for x in (-i.rear_panel_screw_x, i.rear_panel_screw_x):
            hole = cylinder_axis(f.m3_clearance_diameter / 2.0, cut_d, (x, cut_y, z), (0, 1, 0))
            counterbore = cylinder_axis(6.2 / 2.0, 1.6, (x, y0 + e.rear_panel_thickness - 1.1, z), (0, 1, 0))
            part = part.cut(hole).cut(counterbore)
    return part


def rf_bulkhead_d_flat_coupon(
    p: StationParameters = DEFAULT,
    *,
    flat_offsets: tuple[float, float, float] = (2.70, 2.80, 2.90),
) -> cq.Workplane:
    """Three D-flat heights with the rear panel's diameter and clamping land.

    Keep the original notch sizes reproducible for comparison with printed trials.
    """

    thickness = p.enclosure.rear_panel_thickness
    coupon = rounded_panel_xz(60.0, 20.0, thickness, 2.0, 0.0)
    for count, (x, flat_offset) in enumerate(
        zip((20.0, 0.0, -20.0), flat_offsets), start=1,
    ):
        coupon = _cut_rf_bulkhead(coupon, x, 0.0, 0.0, flat_offset, p)
        for index in range(count):
            notch_x = x + (index - (count - 1) / 2.0) * 2.5
            notch = box_at(1.5, thickness + 2.0, 2.4, (notch_x, thickness / 2.0, 10.0))
            coupon = coupon.cut(notch)
    return coupon


def rear_panel_fit_coupon(p: StationParameters = DEFAULT) -> cq.Workplane:
    """Production-orientation rear fit: upright shell frame and flat panel insert."""

    fits = p.fits
    frame_center_z = 20.0
    frame = rounded_panel_xz(54.0, 34.0, 5.0, 4.0, 0.0, 0.0, frame_center_z, 1)
    opening = rounded_panel_xz(
        42.0 + 2.0 * fits.rear_panel_x_per_side,
        22.0 + 2.0 * fits.rear_panel_z_per_side,
        6.0,
        3.0 + fits.rear_panel_x_per_side,
        -0.5,
        0.0,
        frame_center_z,
        1,
    )
    # The foot makes the receiver self-supporting in the same upright Z
    # orientation as the shell.  The separate insert lies flat like the actual
    # rear panel, so the coupon captures the two different print directions.
    foot = box_at(58.0, 18.0, 3.0, (0.0, 2.5, 1.5))
    frame = frame.cut(opening).union(foot)
    insert = rounded_rect_prism(42.0, 22.0, 3.0, 3.0).translate((70.0, 0.0, 0.0))
    return frame.union(insert)


def c8_cutout_coupon(p: StationParameters = DEFAULT) -> cq.Workplane:
    i = p.interfaces
    plate = rounded_panel_xz(55.0, 35.0, 3.2, 4.0, 0.0, 0.0, 0.0, 1)
    cw = i.c8_cutout_width + i.c8_panel_fit_allowance
    ch = i.c8_cutout_height + i.c8_panel_fit_allowance
    cut = _rounded_cutout_xz(cw, ch, i.c8_cutout_corner_radius, 0.0, 0.0, -1.0, 5.2)
    plate = plate.cut(cut)
    for x in (-i.c8_hole_pitch / 2.0, i.c8_hole_pitch / 2.0):
        plate = plate.cut(cylinder_axis(i.c8_hole_diameter / 2.0, 5.2, (x, -1.0, 0.0), (0, 1, 0)))
    return plate


def router_rf_access_coupon(p: StationParameters = DEFAULT) -> cq.Workplane:
    """Full six-port RF window section for real coupling-nut/finger trials."""

    c = p.components
    i = p.interfaces
    width = 5.0 * c.router_sma_pitch + c.router_sma_clearance_diameter
    plate = rounded_panel_xz(110.0, 46.0, 3.2, 5.0, 0.0, 0.0, 0.0, 1)
    opening = _rounded_cutout_xz(width, i.router_rf_window_height, 5.0, 0.0, 0.0, -1.0, 5.2)
    return plate.cut(opening)
