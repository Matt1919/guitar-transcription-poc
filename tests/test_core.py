import unittest, tempfile, json, hashlib
from pathlib import Path
import pretty_midi
from guitar_poc.cli import validate_notes, policy, prepare_output
from guitar_poc.engine import write_midi, reject

class CoreTests(unittest.TestCase):
    def test_invalid_edits_are_rejected(self):
        note={'start':0.,'end':.5,'pitch':60,'velocity':90}
        for change in ({'pitch':60.5},{'pitch':128},{'start':float('nan')},{'end':11},{'velocity':0},{'start':True},{'end':0}):
            with self.subTest(change=change),self.assertRaises(ValueError):
                validate_notes([{**note,**change}],10)

    def test_midi_round_trip_preserves_edits(self):
        notes=validate_notes([{'start':.125,'end':.75,'pitch':67,'velocity':82},{'start':1.,'end':1.5,'pitch':40,'velocity':100}],10)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'edited.mid';write_midi(notes,p)
            reread=pretty_midi.PrettyMIDI(str(p)).instruments[0].notes
            self.assertEqual([n.pitch for n in reread],[67,40])
            self.assertAlmostEqual(reread[0].start,.125,delta=.003)
            self.assertEqual(reread[0].velocity,82)

    def test_existing_review_is_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'notes.json';f.write_text('keep my edits')
            with self.assertRaises(ValueError):prepare_output(d)
            self.assertEqual(f.read_text(),'keep my edits')

    def test_gate_boundary_and_policy_integrity(self):
        p=policy();self.assertFalse(reject({'energy_db':-40,'clap_margin':.02},p))
        self.assertTrue(reject({'energy_db':-40.001,'clap_margin':.1},p))
        self.assertTrue(reject({'energy_db':-4,'clap_margin':.019},p))

if __name__=='__main__':unittest.main()
