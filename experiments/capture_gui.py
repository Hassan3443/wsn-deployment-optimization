"""Run gui.py headlessly, press Run at the default settings with MA selected,
and capture the window once the run has finished.

WSN_CAP_BUDGET overrides the budget field (used only for a smoke test of the
capture path; the report figure uses the default 40,000).
WSN_CAP_OUT is the output XWD (converted to PNG afterwards).
"""
import os, subprocess, sys, time

REPO = "/downloads/repo"
sys.path.insert(0, REPO)
os.chdir(REPO)

import gui

OUT = os.environ.get("WSN_CAP_OUT", "/tmp/gui_shot.xwd")
BUDGET = os.environ.get("WSN_CAP_BUDGET")

app = gui.App()
app.geometry("1280x840+0+0")
app.vars["method"].set("MA")
if BUDGET:
    app.entries["budget"].delete(0, "end")
    app.entries["budget"].insert(0, BUDGET)
app.update_idletasks()
app.update()
t0 = time.time()

def shoot():
    try:
        app.update_idletasks()
        app.update()
        subprocess.run(["xwd", "-root", "-silent", "-out", OUT], check=True)
        print("captured", OUT, "after %.1fs" % (time.time() - t0),
              app.last_result["params"], flush=True)
    finally:
        app.destroy()

def check():
    if app.last_result is not None:
        app.after(400, shoot)
    else:
        print("waiting %.0fs status=%s" % (time.time() - t0, app.status_var.get()), flush=True)
        app.after(1000, check)

app.after(1500, app.run)
app.after(3000, check)
app.mainloop()
print("done %.1fs" % (time.time() - t0), flush=True)
