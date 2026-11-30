"""Kiểm hình học sa bàn 2×2. Chạy: cd in_sa_ban/_nguon && python3 -m unittest -v test_hinh_hoc"""
import itertools
import unittest

import hinh_hoc as G


def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


class SheetLayout(unittest.TestCase):
    def test_sheet_is_square_1200(self):
        self.assertEqual((G.SHEET_W, G.SHEET_H), (1200.0, 1200.0))

    def test_node_centres(self):
        self.assertEqual(G.WORLD, {"J1": (-300.0, 300.0), "J2": (300.0, 300.0),
                                   "J3": (-300.0, -300.0), "J4": (300.0, -300.0)})

    def test_inward_points_to_sheet_centre(self):
        for n in G.NODES:
            x, y = G.WORLD[n]
            lx, ly = G.to_local(n, 100.0, 100.0)
            self.assertLess(abs(x + lx), abs(x), n)
            self.assertLess(abs(y + ly), abs(y), n)

    def test_esp32_rows_at_sheet_edges(self):
        for n in G.NODES:
            r = G.rect_world(n, G.eb_rect())
            if n in ("J3", "J4"):
                self.assertLess(r[3], -G.HALF - G.EDGE, n)      # mép trước
            else:
                self.assertGreater(r[1], G.HALF + G.EDGE, n)    # mép sau

    def test_no_world_overlap(self):
        items = [(n, name, G.rect_world(n, r)) for n in G.NODES for name, r in G.pads(n)]
        items += [(n, "chân trụ", G.rect_world(n, G.foot_rect())) for n in G.NODES]
        for (n1, a, r1), (n2, b, r2) in itertools.combinations(items, 2):
            self.assertFalse(_overlap(r1, r2), f"{n1}:{a} đè {n2}:{b}")

    def test_everything_inside_sheet(self):
        h = G.SHEET_W / 2
        for n in G.NODES:
            for name, r in G.pads(n):
                x0, y0, x1, y1 = G.rect_world(n, r)
                self.assertTrue(-h <= x0 and x1 <= h and -h <= y0 and y1 <= h, f"{n}:{name}")

    def test_simple_layout_pads(self):
        names = {n: [p for p, _ in G.pads(n)] for n in G.NODES}
        self.assertEqual([n for n in G.NODES if any("PI 5" in p for p in names[n])], ["J4"])
        self.assertEqual([n for n in G.NODES if "HUB USB" in names[n]], ["J3"])
        for n in G.NODES:
            self.assertTrue(any(p.startswith("ESP32") for p in names[n]), n)
            self.assertFalse(any(p.startswith(("NGUỒN", "ANT", "X1")) for p in names[n]), n)

    def test_hub_straddles_front_centre(self):
        x0, y0, x1, y1 = G.rect_world("J3", G.hub_rect())
        self.assertAlmostEqual((x0 + x1) / 2, 0.0)
        self.assertLess(y1, -G.HALF - G.EDGE)

    def test_ns_dashes_avoid_all_junctions(self):
        for a, b in G.ns_dashes_world():
            for jy in (-300.0, 300.0):
                self.assertTrue(abs(a - jy) >= G.ZONE and abs(b - jy) >= G.ZONE and not (a < jy < b))

    def test_usb_routes_clear_pole_feet(self):
        plates = [G.rect_world(n, G.foot_rect()) for n in G.NODES]
        for node in G.NODES:
            path = G.usb_path_world(node)
            for (xa, ya), (xb, yb) in zip(path, path[1:]):
                seg = (min(xa, xb) - 3, min(ya, yb) - 3, max(xa, xb) + 3, max(ya, yb) + 3)
                for p in plates:
                    self.assertFalse(_overlap(seg, p), (node, xa, ya, xb, yb))

    def test_all_checks_pass(self):
        bad = [f"{c.item}: {c.value}" for c in G.checks() if not c.ok]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
