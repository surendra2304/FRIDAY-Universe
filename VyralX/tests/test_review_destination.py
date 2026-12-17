from pathlib import Path
import subprocess
import tempfile
import unittest
from app.services.subtitle_review import render_review

class DestinationTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.source = Path(scratch.name) / 'source.mp4'
        self.output = self.source.with_name('review.mp4')
        self.receipt = self.output.with_suffix('.review.json')
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=black:s=120x200:r=10:d=1',
                        '-f','lavfi','-i','sine=duration=1','-c:a','aac',str(self.source)],check=True)
        self.cues = [dict(start_seconds=.1, end_seconds=.9, text='Step')]
    
    def test_blocked_receipt_leaves_no_clip(self):
        self.receipt.mkdir()
        with self.assertRaises(OSError):
            render_review(self.source,self.output,self.cues,'synthetic')
        self.assertFalse(self.output.exists())
        self.assertTrue(self.receipt.is_dir())

    def test_existing_output_is_preserved(self):
        self.output.write_bytes(b'existing artifact')
        with self.assertRaises(FileExistsError):
            render_review(self.source,self.output,self.cues,'synthetic')
        self.assertEqual(self.output.read_bytes(),b'existing artifact')
        self.assertFalse(self.receipt.exists())
