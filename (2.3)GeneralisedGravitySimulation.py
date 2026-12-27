""" This is a generalised form of (2.2)GravityPolarCoordinates.py to be later used in the final simulation of many gravitational bodies 
Leo Gregg-Allured
leogreggallured@gmail.com """

# =====================
#       imports
# =====================

import numpy as np
import pygame as pyg
import math as m

# =====================
#       Functions
# =====================

def polar_variables_pair(body_a, body_b):
    """ Computes the distance between the two objects and
    also the angle they have to one another relative to the horizontal """
    difference = np.subtract(body_b.get_position(), body_a.get_position())
    theta = m.atan2(difference[1],difference[0])
    magnitude_quadriture = np.sum(np.square(difference))
    return theta, difference, magnitude_quadriture

def force_pair(body_a, body_b, # Planet objects
               theta, magnitude_quadriture, # polar variables for the corresponding pair
               G # constants
               ):
    """ Calculate the force on body_a from body_b """

    trig_array=np.array([m.cos(theta), m.sin(theta)])
    gravity_mag = ((G*body_a.get_mass()*body_b.get_mass())/(magnitude_quadriture))
    return np.multiply(trig_array, gravity_mag) # Returns array [force_x, force_y]

def update_position(body_a, force_a,# Planet and resultant force acting on a
                    time_step, # constants
                    ):
    """ Function for calculating the updated position of body_a 
    from the effects of gravity from body_b """

    position_prev = body_a.get_position()
    initial_velocity = body_a.get_velocity()

    position_step = np.add((initial_velocity * time_step), ((1/2)*(force_a/body_a.get_mass())*(time_step**2)))
    position_new = np.add(position_prev, position_step)

    # update velocity
    body_a.velocity = (np.subtract(position_new, position_prev)) / time_step

    return position_new
    
# =====================
#         Classes
# =====================

class planet:
    def __init__(self,colour,mass,position,velocity,radius):
        """ Class of planet objects with radii sizes positions
        and velocities, can call these individually with this class
        or use the planetgroup class to act on all at once """
        self.colour = colour
        self.mass = mass
        self.position = position
        self.velocity = velocity
        self.radius = radius

    # properties of the planets
    def get_colour(self):
        return self.colour
    def get_mass(self):
        return self.mass
    def get_position(self):
        return self.position
    def get_velocity(self):
        return self.velocity
    def get_radius(self):
            return self.radius

    # draw the planet on the screen
    def draw(self, surface):
        center = self.position
        pyg.draw.circle(surface, self.colour, center, self.radius)

class planetgroup:
    """ This class is for functions that apply for all the planets
    for example drawing them on the screen """
    def __init__(self, planets):
        self.planets = list(planets)
    def draw(self, surface):
        for planet in self.planets:
             planet.draw(surface)

    # dual loop to iterate over all objects to find the resultant effects
    # of gravity on each object from every other object

    def update_position_all(self, G, time_step):
        # for every planet check the effects of all other planets on them
        new_positions = []
        for i in range(len(self.planets)):

            planet_i = self.planets[i]
            forces_i = []
            for j in range(len(self.planets)):
                planet_j = self.planets[j]
                # make sure we are calculating updates from different planets
                if planet_j != planet_i:

                    theta, difference, magnitude_quadriture = polar_variables_pair(planet_i, planet_j)
                    force_ij = force_pair(planet_i, planet_j, theta, magnitude_quadriture, G)
                    forces_i.append(force_ij) # update the forces list

            # generate new list of planets which is the old ones with the changes
            resultant_force_i = np.sum(np.array(forces_i), axis=0)
            planet_i_position = update_position(planet_i, resultant_force_i, time_step)
            new_positions.append(planet_i_position)

        # update the objects with their new position
        for i in range(len(self.planets)):
            planet_i = self.planets[i]
            planet_i.position = new_positions[i]


class trail_object:
    def __init__(self, r, g, b, transparency, planet, position, delete_que):
                self.colour = (r, g, b, transparency*255)
                self.planet = planet
                self.position = position
                self.transparency = transparency
                self.delete_que = delete_que

    def update(self):
        cutoff_distance = 100 # measured in pixels
        planet = self.planet
        planet_position = planet.get_position()
        distance = np.sqrt(np.sum(np.square(np.subtract(planet_position, self.position)))) # the qaudriture distance between the trail object and the planet
        # update the transparency and ensure that it is within the range 0 to 100
        self.transparency = 1 - (distance / cutoff_distance)
        alpha = int(max(0, min(255, self.transparency * 255)))
        self.colour = (self.colour[0], self.colour[1], self.colour[2], alpha)
        
        # check if the object is within the allowed distance
        if distance >= cutoff_distance:
            self.delete_que = True

    def draw(self, surface):
        center = self.position
        radius = 2
        print(self.colour)
        pyg.draw.circle(surface,self.colour, center, radius)

        
class trails:
        """ Each trail is a dictionary corresponding to a chosen planet
        and constructed of objects in the trial_object class 
        
        this class holds the process for updating all of the trails each frame
        the function for updating one trial is held in the trial_object class"""

        def __init__(self, trails):
            self.trails = list(trails)

        def update_all(self):
            for i in range(len(self.trails)):
                trail_i = self.trails[i]
                # update the transparancy and delete que flag for each object
                delete_list = []
                for key, object in trail_i.items():
                    object.update()
                    if object.delete_que:
                        delete_list.append(key)
                    print(object)

                # clear the delete que... delete all of the trail objects whewre delete_que = True
                for key in delete_list:
                    del trail_i[key]

        def draw_all(self, surface):
            for i in range(len(self.trails)):
                trail_i = self.trails[i]
                for key, object in trail_i.items():
                    object.draw(surface)

                    
        
# =====================
#         Main
# =====================
def main():
    """ Main function, holds the pygame script for generating each frame"""

    # =====================
    #      Pygame Init
    # =====================

    screen_size = (2880, 1920)
    pyg.init()
    screen = pyg.display.set_mode(screen_size)
    trail_surface =pyg.Surface(screen_size, pyg.SRCALPHA)
    clock=pyg.time.Clock()
    running = True
    framerate = 120
    currentframe = 0
    time = 1/framerate

    # =====================
    #      Physics Init 
    # =====================

    # create planets
    red = planet(
        "red", # colour
        2000,  # Mass
        (np.array(screen_size)/2),  # Position
        np.array([600,0]), # Initial velocity
        10 # Radius 
    )
    blue = planet(
        "blue",
        7500,
        (np.add((np.array(screen_size)/2),
        np.array([0,-400]))), np.array([0,0]),
        10
    )
    yellow = planet(
        "yellow",
        100,
        (np.add((np.array(screen_size)/2),
        np.array([1000,100]))), np.array([0,0]),
        10
    )
    purple = planet(
        "purple",
        500,
        (np.add((np.array(screen_size)/2),
        np.array([-700,-700]))), np.array([0,0]),
        10
    )

    allobjects = planetgroup([red, blue, yellow, purple])

    # Constants 
    pi = 3.14159
    G = 40000 # Gravitational constant

    # ====================
    #  Trail dictionarys
    # ====================

    red_trail = {
        "dot1" : trail_object(255,255,255,0,red,red.position.copy(),False)
    }
    blue_trail = {
        "dot1" : trail_object(255,255,255,0,blue,blue.position.copy(),False)
    }
    yellow_trail = {
         "dot1" : trail_object(255,255,255,0,yellow,yellow.position.copy(),False)
        }
    purple_trail = {
        "dot1" : trail_object(255,255,255,0,purple,purple.position.copy(),False)
    }

    alltrails = trails([red_trail, blue_trail, yellow_trail, purple_trail])


    while running:

        #poll for events
        # pyg.QUIT event means the user clicked X to close your window
        for event in pyg.event.get():
            if event.type == pyg.QUIT:
                running = False

        screen.fill("black") # fills the screen with the colour black
        trail_surface.fill((255, 255, 255, 0))

        # =====================
        #     Begin frame 
        # =====================

        # get the new positions of the planets
        allobjects.update_position_all(G, time)

        # draw the planets in their new positions
        allobjects.draw(screen)

        # create new trail object in the chosen dictionary 
        red_trail[f"dot{currentframe}"] = trail_object(255,255,255,0,red,red.position.copy(), False)
        blue_trail[f"dot{currentframe}"] = trail_object(255,255,255,0,blue,blue.position.copy(), False)
        yellow_trail[f"dot{currentframe}"] = trail_object(255,255,255,0,yellow,yellow.position.copy(), False)
        purple_trail[f"dot{currentframe}"] = trail_object(255,255,255,0,purple,purple.position.copy(), False)

        #update the trails and draw them
        alltrails.update_all()
        alltrails.draw_all(trail_surface)

        screen.blit(trail_surface, (0, 0)) # copies both surfaces into one

        # =====================
        #     End of frame 
        # =====================

        pyg.display.flip()

        currentframe += 1
        print(currentframe)

        clock.tick(framerate)

    pyg.quit()

    return

if __name__ == "__main__":
    main()