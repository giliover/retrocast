import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest

spec=importlib.util.spec_from_file_location('settings_under_test',Path(__file__).resolve().parents[1]/'retro_live/ui/components/settings.py')
settings=importlib.util.module_from_spec(spec)
spec.loader.exec_module(settings)

class LayoutTests(unittest.TestCase):
    def test_grid_alignment_and_bounds(self):
        h=settings.SettingsMixin()
        h.tr=lambda key:key
        h.session=SimpleNamespace(config=SimpleNamespace(priority='balanced',language='auto',quality='auto',fps_limit=0,model='base',delay=15),video=SimpleNamespace(paused=False))
        h.subtitle=True; h.volume=.8; h.audio_muted=False; h.preferences=SimpleNamespace(theme='phosphor',language='pt')
        h.palette=SimpleNamespace(accent=1,text=2); h.tiny=None
        for width in (640,800,1180,1580):
            calls=[]
            h.txt=lambda label,x,y,*args,maxwidth: calls.append((label,x,y,maxwidth))
            h.draw_settings(width,100)
            cols=settings.settings_columns(width)
            self.assertEqual(len(calls),16)
            self.assertEqual(len({x for _,x,_,_ in calls}),cols)
            for i,(_,x,y,mw) in enumerate(calls):
                self.assertEqual(y,107+(i//cols)*20)
                self.assertLessEqual(x+mw,width-20)
                self.assertLess(y+13,100+h.settings_height(width))
            self.assertTrue(any(label.startswith('[M]') for label,*_ in calls))
            self.assertTrue(any(label.startswith('[N]') for label,*_ in calls))
