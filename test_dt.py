import sys
sys.path.insert(0, r'C:\Users\Xentry\Desktop\diagnoza-viitoruli')
import asyncio
asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
from ui.app import AiDiagApp
import tkinter as tk

root = tk.Tk()
app = AiDiagApp(root)

# Let it animate for a few frames
for _ in range(5):
    root.update()
    __import__('time').sleep(0.1)

root.after(100, root.destroy)
root.mainloop()
print("OK - Auto-stream Digital Twin test passed")
