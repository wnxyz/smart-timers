import importlib.util
from pathlib import Path
import unittest
spec = importlib.util.spec_from_file_location("event_rules", Path(__file__).parents[1]/"custom_components/smart_timers/event_rules.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class TestEventSensors(unittest.TestCase):
    def test_legacy(self): self.assertEqual(m.sensor_entities({"entity":"binary_sensor.front"}), ["binary_sensor.front"])
    def test_multiple(self): self.assertEqual(m.sensor_entities({"entities":["binary_sensor.front","binary_sensor.back"]}), ["binary_sensor.front","binary_sensor.back"])
    def test_deduplicate(self): self.assertEqual(m.sensor_entities({"entities":["binary_sensor.front","binary_sensor.front","switch.x",None]}), ["binary_sensor.front"])
    def test_clear(self): self.assertEqual(m.sensor_entities({"entity":"binary_sensor.front","entities":[]}), [])
    def test_empty(self): self.assertEqual(m.sensor_entities({}), [])
    def test_bad_input(self): self.assertEqual(m.sensor_entities({"entities":42}), [])
