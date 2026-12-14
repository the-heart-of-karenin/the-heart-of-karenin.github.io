import os
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

import publisher


class DraftTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        data = Path(folder.name)
        self.enterContext(patch.object(publisher, 'DATA', data))
        for i in range(32):
            entry = dict(publisher.new_entry(), title=str(i), body='test')
            path = data / (entry['id'] + '.json')
            publisher.atomic_json(path, entry)
            os.utime(path, (1700000000+i, 1700000000+i))
        root = tk.Tk()
        root.geometry('+5000+5000')
        self.addCleanup(root.destroy)
        self.app = publisher.App(root)
        root.update()
        self.box = self.app.drafts
        self.box.yview(16)
        self.original = list(self.app.draft_paths)
        self.select(20)

    def select(self, index):
        self.box.selection_clear(0, 'end')
        self.box.selection_set(index)
        self.box.event_generate('<<ListboxSelect>>')
        self.app.root.update()

    def test_browse(self):
        with patch.object(publisher, 'atomic_json') as write:
            for i in (18, 22, 19):
                self.select(i)
                self.app.autosave()
                self.app.save(True)
                self.assertEqual(self.box.nearest(0), 16)
                self.assertEqual(self.app.draft_paths, self.original)
                self.assertEqual(self.box.curselection(), (i,))
            write.assert_not_called()

    def test_edit(self):
        self.app.body.insert('end', '!')
        self.app.root.update()
        self.assertEqual(self.app.draft_paths[0], self.original[20])
        self.assertEqual(self.box.curselection(), (0,))
        self.assertEqual(self.app.draft_paths[self.box.nearest(0)], self.original[16])
        self.app.body.insert('end', '?')
        self.select(21)
        self.select(0)
        self.assertEqual(self.app.body.get('1.0', 'end-1c'), 'test!?')
        self.select(19)
        self.app.title.set('changed')
        self.app.root.update()
        self.assertIn('changed', self.box.get(0))
        self.assertEqual(self.app.draft_paths[self.box.nearest(0)], self.original[16])

