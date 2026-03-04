# Bounce!

A small 2D puzzle game made in Pygame.

## Installation

You need pip installed on your computer. 
Run these commands:  

     git clone https://github.com/loki-the-god/bounce.git
     cd bounce

If you want to run the Python file directly, you'll need pygame-ce installed. If you don't have it, run: 

     pip install pygame-ce

Then run main.py.

If you want to compile it to an executable, you'll need PyInstaller installed. If you don't have it, run:

     pip install pyinstaller

Then run:

     cd bounce
     pyinstaller main.py --onefile --noconsole --add-data "assets:assets" --add-data "data:data"

And run the generated executable inside the dist folder.

## Controls
Use the arrow keys to move the ball.  
Use the mouse to click on the buttons.
