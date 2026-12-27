"""TDD test suite for Hardware-Knowledge-Graph-MCP (RED -> GREEN -> REFACTOR)."""
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from hwkg.graph import scan_directory  # noqa: E402
from hwkg.mcp_server import handle_request  # noqa: E402
from hwkg.parsers import (  # noqa: E402
    parse_arduino_cpp,
    parse_bom_csv,
    parse_cad_params,
    parse_fluidnc_yaml,
)
from hwkg.render import render_html  # noqa: E402


class TestHardwareKnowledgeGraph(unittest.TestCase):
    def test_parse_arduino_pins_structs_and_can_ids(self):
        code = """
        #include <SPI.h>
        #define PIN_SCK 12
        #define NRF_CE  10
        #define PIN_DUP 12
        const uint16_t CMD_ID = 0x100;
        struct __attribute__((packed)) ControlPacket {
          uint16_t ch1;
        };
        """
        res = parse_arduino_cpp(code, "tx.ino")
        self.assertEqual(len(res["pins"]), 3)
        self.assertIn("SPI.h", res["includes"])
        self.assertIn("ControlPacket", res["structs"])
        self.assertIn("0x100", res["can_ids"])

    def test_parse_fluidnc_yaml_gpios(self):
        yml = """
        board: "ESP32-S3"
        axes:
          x:
            motor0:
              limit_neg_pin: gpio.15:low:pu
              stepstick:
                step_pin: gpio.42
                direction_pin: gpio.41:low
          y:
            motor0:
              stepstick:
                step_pin: gpio.42
        """
        res = parse_fluidnc_yaml(yml, "config.yaml")
        pin_nums = [p["gpio"] for p in res["pins"]]
        self.assertEqual(pin_nums, ["15", "42", "41", "42"])

    def test_parse_bom_csv(self):
        csv_txt = "Reference,Value,Footprint,Qty\nU1,STM32G474RET6,LQFP-64,1\nU2,DRV8353S,VQFN-48,1\n"
        res = parse_bom_csv(csv_txt, "bom.csv")
        self.assertEqual(len(res["parts"]), 2)
        self.assertEqual(res["parts"][0]["value"], "STM32G474RET6")

    def test_parse_cad_params_scad_and_py(self):
        scad = "oled_w = 27.3;\nwall = 1.6;\nmodule front() {}\n"
        r1 = parse_cad_params(scad, "case.scad")
        self.assertTrue(any(p["name"] == "oled_w" and p["value"] == "27.3" for p in r1["params"]))
        self.assertIn("front", r1["modules"])

        py_cad = "IN_W = 12.4\nWALL = 1.2\ndef build_lid():\n    pass\n"
        r2 = parse_cad_params(py_cad, "lid.py")
        self.assertTrue(any(p["name"] == "IN_W" and p["value"] == "12.4" for p in r2["params"]))
        self.assertIn("build_lid", r2["modules"])

    def test_scan_and_detect_gpio_collision(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "fw.ino").write_text("#define PIN_A 12\n#define PIN_B 12\n#define PIN_C 13\n", encoding="utf-8")
            (d / "bom.csv").write_text("Reference,Value,Footprint\nU1,ESP32-S3,QFN56\n", encoding="utf-8")
            graph = scan_directory([d])
            self.assertEqual(len(graph["conflicts"]), 1)
            self.assertEqual(graph["conflicts"][0]["gpio"], "12")
            self.assertEqual(set(graph["conflicts"][0]["symbols"]), {"PIN_A", "PIN_B"})
            self.assertGreaterEqual(graph["stats"]["nodes"], 4)
            html = render_html(graph)
            self.assertIn("window.__HWKG__ =", html)
            self.assertIn("GPIO 12", html)

    def test_mcp_jsonrpc_initialize_list_and_call(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "robot.ino").write_text("#define MOTOR_PIN 10\n", encoding="utf-8")
            init_resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
            self.assertEqual(init_resp["result"]["serverInfo"]["name"], "hardware-knowledge-graph-mcp")

            list_resp = handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
            names = {t["name"] for t in list_resp["result"]["tools"]}
            self.assertTrue({"hw_scan", "hw_audit_conflicts", "hw_query_pin"}.issubset(names))

            call_resp = handle_request({
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "hw_query_pin", "arguments": {"paths": [str(d)], "gpio": "10"}},
            })
            payload = json.loads(call_resp["result"]["content"][0]["text"])
            self.assertEqual(len(payload["matches"]), 1)
            self.assertEqual(payload["matches"][0]["symbol"], "MOTOR_PIN")


if __name__ == "__main__":
    unittest.main()
