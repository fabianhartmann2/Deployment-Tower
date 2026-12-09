"""High-risk interface fit coupons."""

from __future__ import annotations

from collections import OrderedDict

import cadquery as cq

from .base import mac_button_coupon
from .handle import handle_mount_coupon, leather_strap_thread_coupon
from .logo_panel import logo_mount_coupon
from .parameters import DEFAULT, StationParameters
from .power_compartment import insert_boss_coupon
from .prototype_v4 import (
    cap_dovetail_fit_coupon_v1,
    cap_dovetail_fit_coupon_v2,
    logo_magnet_fit_coupon_v1,
    logo_magnet_fit_coupon_v2,
    rear_io_fit_coupon_v1,
    rear_io_mount_coupon_v2,
    rear_io_mount_coupon_v3,
    rear_io_mount_coupon_v4,
    rear_io_mount_coupon_v5,
    rear_io_mount_coupon_v6,
    rear_io_mount_coupon_v7,
    rf_bulkhead_fit_coupon_v1,
)
from .rear_panel import c8_cutout_coupon, rear_panel_fit_coupon, rf_bulkhead_d_flat_coupon, router_rf_access_coupon
from .shell import m4_seam_insert_coupon
from .wifi_dock import wifi_dock_coupon


def fit_coupons(p: StationParameters = DEFAULT) -> OrderedDict[str, cq.Workplane]:
    rf_flat = p.prototype_v4.rf_bulkhead_flat_offset
    return OrderedDict(
        (
            ("coupon_c8_cutout", c8_cutout_coupon(p)),
            ("coupon_insert_boss", insert_boss_coupon(p)),
            ("coupon_m4_seam_insert", m4_seam_insert_coupon(p)),
            ("coupon_rear_panel_fit_v2", rear_panel_fit_coupon(p)),
            ("coupon_logo_mount", logo_mount_coupon(p)),
            ("coupon_handle_mount", handle_mount_coupon(p)),
            ("coupon_leather_strap_thread", leather_strap_thread_coupon(p)),
            ("coupon_wifi_dock_v2", wifi_dock_coupon(p)),
            ("coupon_mac_button_recess", mac_button_coupon(p)),
            ("coupon_router_rf_access", router_rf_access_coupon(p)),
            ("coupon_rear_io_v1", rear_io_fit_coupon_v1(p)),
            ("coupon_rear_io_mount_v2", rear_io_mount_coupon_v2(p)),
            ("coupon_rear_io_mount_v3", rear_io_mount_coupon_v3(p)),
            ("coupon_rear_io_mount_v4", rear_io_mount_coupon_v4(p)),
            ("coupon_rear_io_mount_v5", rear_io_mount_coupon_v5(p)),
            ("coupon_rear_io_mount_v6", rear_io_mount_coupon_v6(p)),
            ("coupon_rear_io_mount_v7", rear_io_mount_coupon_v7(p)),
            ("coupon_rf_bulkhead_v1", rf_bulkhead_fit_coupon_v1(p)),
            ("coupon_rf_bulkhead_d_flat", rf_bulkhead_d_flat_coupon(p)),
            ("coupon_rf_bulkhead_d_flat_v2", rf_bulkhead_d_flat_coupon(
                p, flat_offsets=(rf_flat - 0.05, rf_flat, rf_flat + 0.05)
            )),
            ("coupon_logo_magnet_v1", logo_magnet_fit_coupon_v1(p)),
            ("coupon_logo_magnet_v2", logo_magnet_fit_coupon_v2(p)),
            ("coupon_cap_dovetail_v1", cap_dovetail_fit_coupon_v1(p)),
            ("coupon_cap_dovetail_v2", cap_dovetail_fit_coupon_v2(p)),
        )
    )
