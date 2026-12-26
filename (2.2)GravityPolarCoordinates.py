"""This is the second version of the code in the process to creating the final simulation of the solar system.
Most of the code is taken from the first attempt "(2.1)Gravity.py"
Leo Gregg-Allured
leogreggallured@gmail.com
Oct 12th 2026 """

##### Imports #####

import pygame as pyg
import math as m
import time as t
import numpy as np

##### Functions #####

def Polar_variables(Pos_red_x, Pos_red_y, Pos_blue_x, Pos_blue_y):
    """ This is a function to calculate the polar variables used in the resultant force functions """
    x_diff = (Pos_blue_x - Pos_red_x) 
    y_diff = (Pos_blue_y - Pos_red_y)
    theta = m.atan2(y_diff, x_diff) # Refer to the lab book for derivation
    return theta, x_diff, y_diff

def Polar_variables_dict(Red, Blue):
    """ This is a function t
    o calculate the polar variables used in the resultant force functions """
    #Unpack the dictionaries
    Pos_red = Red.get("Position")
    Pos_blue = Blue.get("Position")

    x_diff = (Pos_blue[0] - Pos_red[0]) 
    y_diff = (Pos_blue[1] - Pos_red[1])
    theta = m.atan2(y_diff, x_diff) # Refer to the lab book for derivation

    print(x_diff, y_diff, theta)
    
    return theta, x_diff, y_diff

def Polar_variables_class(Red_class, Blue_class):
    """ Computes the distance between the two objects and also the angle they have to one another relative to the horizontal """
    difference = np.subtract(Blue_class.getPosition(), Red_class.getPosition() )
    theta = m.atan2(difference[1],difference[0])
    magnitude_qaudriture = np.sum(np.square(difference))
    return theta, difference, magnitude_qaudriture

def Forces (Pos_red_x, Pos_red_y, Pos_blue_x, Pos_blue_y, G, Red_mass, Blue_mass):
    """ Computes the resultant force in the x direction """
    theta, x_diff, y_diff = Polar_variables(Pos_red_x, Pos_red_y, Pos_blue_x, Pos_blue_y)

    resultant_force_x = ((G*Red_mass*Blue_mass) / (x_diff**2 + y_diff**2)) * m.cos(theta) # Refer to lab book for derivation 
    resultant_force_y = ((G*Red_mass*Blue_mass) / (x_diff**2 + y_diff**2)) * m.sin(theta) 
    return resultant_force_x, resultant_force_y

def Forces_class(Red_class, Blue_class,G):
    """ Compute the Forces on each object"""
    theta, _, magnitude_qaudriture = Polar_variables_class(Red_class, Blue_class)

    Force_x = ((G*Red_class.getMass()*Blue_class.getMass())/(magnitude_qaudriture)) * np.cos(theta) # Returns the magnitude of force on red in x
    Force_y = ((G*Red_class.getMass()*Blue_class.getMass())/(magnitude_qaudriture)) * np.sin(theta)

    return np.array([Force_x,Force_y])

def Get_red_pos_class(Red_class, Blue_class, time_step, G):
    """ Compute the next position step in x and y with suvat """

    # Get the variables to compute the next position of red
    Pos_red_previous = Red_class.getPosition()
    Initial_velocity_red = Red_class.getVelocity()
    Force_Red = Forces_class(Red_class, Blue_class, G)

    Pos_red_step = np.add((Initial_velocity_red*time_step),((1/2)*(Force_Red/Red_class.getMass())*(time_step**2))) # vector sum of x and y components with suvat 
    Pos_red = np.add(Pos_red_previous, Pos_red_step)

    #update the velocity
    Red_class.velocity = (np.subtract(Pos_red, Pos_red_previous)) / time_step

    return Pos_red

def Get_red_pos(Pos_red_x, Pos_red_y, Pos_blue_x, Pos_blue_y, time, G, Red_mass, Blue_mass):
    """ Computes the next position in x and y for red with suvat"""

    global Initialvelocity_red_x
    global Initialvelocity_red_y

    theta, x_diff, y_diff = Polar_variables(Pos_red_x, Pos_red_y, Pos_blue_x, Pos_blue_y)
    Force_x, Force_y = Forces(Pos_red_x, Pos_red_y, Pos_blue_x, Pos_blue_y, G, Red_mass, Blue_mass)

    Pos_red_x_old = Pos_red_x
    Pos_red_y_old = Pos_red_y

    Pos_red_x += Initialvelocity_red_x*time + (1/2)*(Force_x/Red_mass)*(time**2)
    Pos_red_y += Initialvelocity_red_y*time + (1/2)*(Force_y/Red_mass)*(time**2)

    Initialvelocity_red_x = (Pos_red_x - Pos_red_x_old)/time # Update the initial velocity
    Initialvelocity_red_y = (Pos_red_y - Pos_red_y_old)/time

    
    return Pos_red_x, Pos_red_y

##### Classes #####

class objects:
    def __init__(self,colour,mass,position,velocity):
        self.colour = colour
        self.mass = mass
        self.position = position
        self.velocity = velocity

    def getColour(self):
        return self.colour
    def getMass(self):
        return self.mass
    def getPosition(self):
        return self.position
    def getVelocity(self):
        return self.velocity
    
##### Main #####
def main():
    """ This is the main function """

    debug = True 

    ##### initialising pygame #####
    screen_y = 1920
    screen_x = 2880
    pyg.init()
    screen = pyg.display.set_mode((screen_x, screen_y))
    clock = pyg.time.Clock()
    running = True
    Framerate = 120
    current_frame = 0
    time = 1/Framerate

    ##### Object variables #####
    Red = { # Dictionary defining all the variables associated with Red
        'Mass' : 2000,
        'Position' : np.array([screen_x/2,(screen_y/2)+400]),
        'InitialVelocity' : [600, 0]
    }
    Blue = {
        'Mass' : 7500,
        'Position' : np.array([screen_x/2,(screen_y/2)]),
        'InitialVelocity' : [0, 0]
        }

    Red_class = objects("red", 2000, np.array([screen_x/2,(screen_y/2)+400]),np.array([600,0]))
    Blue_class = objects("blue", 7500, np.array([screen_x/2,(screen_y/2)]),np.array([0,0]))

    Pos_red_x = screen_x / 2 
    Pos_red_y = screen_y / 2 + 400
    Red_mass = 2000
    global Initialvelocity_red_x
    global Initialvelocity_red_y
    Initialvelocity_red_x = 600
    Initialvelocity_red_y = 0

    Pos_blue_x = screen_x / 2 
    Pos_blue_y = screen_y / 2 
    Blue_mass = 7500
    global Initialvelocity_blue_x 
    global Initialvelocity_blue_y
    Initialvelocity_blue_x = 0
    Initialvelocity_blue_y = 0 

    ##### Scientific constants #####
    pi = 3.14159
    G = 40000 #this can be any constant and will later be set to the big G constant for gravity we know in real units for the solar system simulation

    while running:
        #t.sleep(0.2)

        # poll for events
        # pyg.QUIT event means the user clicked X to close your window
        for event in pyg.event.get():
            if event.type == pyg.QUIT:
                running = False

        screen.fill("white") # fills the screen with the colour white

       #This body of code is where each frame is drawn out and rendered


        Pos_red_x, Pos_red_y =  Get_red_pos(Pos_red_x, Pos_red_y, Pos_blue_x, Pos_blue_y, time, G, Red_mass, Blue_mass)

        # Get the new position for the frame
        Pos_red = Get_red_pos_class(Red_class, Blue_class, time, G)
        # update position for next frame
        Red_class.position = Pos_red
        Pos_red_combined = np.array([Pos_red_x, Pos_red_y])
        print(Pos_red_combined)
        print(Pos_red)

        pyg.draw.circle( #Render the first circle "red"
            screen,
            "red",
            Pos_red,
            40
        )

        pyg.draw.circle( #Render the second circle "blue"
            screen,
            "blue",
            (Pos_blue_x, Pos_blue_y),
            40
        )

        pyg.display.flip()

        current_frame += 1
        print(current_frame)

        clock.tick(Framerate)

    pyg.quit()

if __name__ == "__main__":
    main()