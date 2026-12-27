import importlib.util
from pathlib import Path
import tempfile
import unittest

spec=importlib.util.spec_from_file_location("range_export",Path(__file__).resolve().parents[2]/"tools/range_export.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class ExportTests(unittest.TestCase):
    def test_outage_track_and_invalid_gps(self):
        base="abcdef01,12345678,TRACK,1000,1796246000000,2,1,375000000,1270000000,100,RX,7,125,8,2,1,55,-105,-3,32767,127,-2147483648,-2147483648,0,0,0,0"
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"S00001.TXT"
            path.write_text("# header\n# 00:00:01 사건 — RANGE,"+base+"\n"+"RANGE,"+base.replace("2,1,375000000","0,0,375000000")+"\n")
            rows=module.read_events([path])
            self.assertEqual(rows[0]["latitude"],37.5)
            self.assertEqual(rows[1]["latitude"],"")
            csv_path,geo=module.export(rows,Path(temp)/"result")
            self.assertTrue(csv_path.exists())
            import json
            self.assertEqual(len(json.loads(geo.read_text())["features"]),1)
    def test_reject_truncated_row(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"broken.TXT"; path.write_text("RANGE,abc,def,TX\n")
            with self.assertRaises(ValueError): module.read_events([path])

    def test_ack_loss_can_be_matched_to_peer_reception(self):
        base="abcdef01,12345678,ACK_TIMEOUT,1000,1796246000000,2,1,375000000,1270000000,100,TX,7,125,8,2,1,55,-105,-3,32767,127,-2147483648,-2147483648,1,0,1,0"
        with tempfile.TemporaryDirectory() as temp:
            tx=Path(temp)/"tx.TXT"; rx=Path(temp)/"rx.TXT"
            tx.write_text("RANGE,"+base+"\n")
            rx.write_text("RANGE,"+base.replace("ACK_TIMEOUT","RX").replace(",TX,",",RX,")+"\n")
            self.assertEqual(module.read_events([tx])[0]["peer_rx_seen_in_inputs"],0)
            self.assertEqual(module.read_events([tx,rx])[0]["peer_rx_seen_in_inputs"],1)
            rx.write_text(rx.read_text().replace("12345678","87654321"))
            self.assertEqual(module.read_events([tx,rx])[0]["peer_rx_seen_in_inputs"],0)

if __name__=="__main__": unittest.main()
