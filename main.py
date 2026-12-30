"""TP1, TP2 et TP3 d'informatique graphique. 
Construit et enregistre les images des TP. 
Pour l'exécuter : exécuter le main.py (ce fichier)"""

from image import save_image_to_file
import numpy as np
from pyglm import glm
from classes.camera import Camera
from classes.objects.sphere import Sphere
from classes.objects.plane import Plane

screen_width = 800
screen_height = 600

#Caméra qui regarde vers +z, avec un fov vertical de 90°
camera = Camera(90, screen_height, screen_width, (0,0,0), (0,0,1))
#Caméra pour le TP3, qui a un changement de taille car la dimension des images du TP a changé
cameraTP3 = Camera(90, 450, screen_width, (0,0,0), (0,0,1))

sphere = Sphere((0, 0, 4), 1, (0, 1, 0))
#Plans du TP1 définis dans l'énoncé
planes_TP1 = [
    Plane((5, 0, 0), (-1, 0, 0), (1.0, 0.0, 0.0)), #gauche, rouge
    Plane((-5, 0, 0), (1, 0, 0), (0.0, 0.0, 1.0)), #droite, bleu
    Plane((0, 3, 0), (0, -1, 0), (1.0, 0.0, 1.0)), #haut, magenta
    Plane((0, -3, 0), (0, -1, 0), (1.0, 1.0, 0.0)), #bas, jaune
    Plane((0, 0, -5), (0, 0, 1), (0.0, 1.0, 1.0)), #derrière, cyan
    Plane((0, 0, 5), (0, 0, -1), (0.0, 0.0, 0.0)), #fond noir
]
light = glm.vec3(0,2,2) #Position de la lumière
#Mêmes plans que le TP1, correction de la normale du sol, et couleur du plan avant et arrière inversées
planes_TP2 = [
    Plane((5, 0, 0), (-1, 0, 0), (1.0, 0.0, 0.0)),
    Plane((-5, 0, 0), (1, 0, 0), (0.0, 0.0, 1.0)),
    Plane((0, 3, 0), (0, -1, 0), (1.0, 0.0, 1.0)),
    Plane((0, -3, 0), (0, 1, 0), (1.0, 1.0, 0.0)),
    Plane((0, 0, -5), (0, 0, 1), (0.0, 0.0, 0.0)),
    Plane((0, 0, 5), (0, 0, -1), (0.0, 1.0, 1.0)),
]

#Pour le TP3, on met l'indice de réfraction et la capacité de réflexion pour la sphère
sphereTP3 = Sphere((0,0,4), 1, (1,1,1), 1.33, True)
#Mêmes plans que le TP2, couleur du fond et de derrière la caméra qui change
planes_TP3 = [
    Plane((5, 0, 0), (-1, 0, 0), (1.0, 0.0, 0.0)),
    Plane((-5, 0, 0), (1, 0, 0), (0.0, 0.0, 1.0)),
    Plane((0, 3, 0), (0, -1, 0), (1.0, 0.0, 1.0)),
    Plane((0, -3, 0), (0, 1, 0), (1.0, 1.0, 0.0)),
    Plane((0, 0, -5), (0, 0, 1), (0.0, 1.0, 1.0)),
    Plane((0, 0, 5), (0, 0, -1), (0.0, 1.0, 0.0)),
]

def generate_images_TP1(sphere, planes):
    """Fonction qui regroupe les images (et leur génération) du TP1, qui correspondent à ce qui est attendu dans le sujet. 
    Prend en paramètre la sphère de la scène, ainsi que les plans présents"""
    image1 = camera.render_image()
    save_image_to_file(image1, "image1.png")
    image2 = camera.render_image_rays()
    save_image_to_file(image2, "image2.png")
    image3 = camera.render_scene([sphere])
    save_image_to_file(image3, "image3.png")
    image4 = camera.render_scene([sphere] + planes)
    save_image_to_file(image4, "image4.png")

def generate_images_TP2(sphere, planes1, planes2, light):
    """Fonction qui regroupe les images (et leur génération) du TP2, qui correspondent à ce qui est attendu dans le sujet. 
    Prend en paramètre la sphère de la scène, ainsi que les plans présents (du TP1 pour l'image 5 et du TP2 pour le reste).
    Prend aussi en paramètre la position de la lumière"""
    image5 = camera.render_scene_anti_aliasing([sphere] + planes1)
    save_image_to_file(image5, "image5.png")
    image6 = camera.render_scene_light([sphere] + planes2, light)
    save_image_to_file(image6, "image6.png")
    image7 = camera.render_scene_shadows([sphere] + planes2, light)
    save_image_to_file(image7, "image7.png")
    image8 = camera.render_scene_phong([sphere] + planes2, light, 0.1, 1, 0.1, 32)
    save_image_to_file(image8, "image8.png")


def generate_images_TP3(sphere, planes, light):
    """Fonction qui regroupe les images (et leur génération) du TP3, qui correspondent à ce qui est attendu dans le sujet. 
    Prend en paramètre la sphère de la scène, ainsi que les plans présents dans la scène, ceux du TP3. 
    Prend aussi en paramètres la position de la lumière. 
    
    Pour une question de clarté, j'ai décidé de faire une méthode par exercice du TP. Elles se ressemblent beaucoup. 
    Un autre choix aurait pu être de faire une seule fonction qui ferait les 3 images, et passer 
    - pour l'image 1 une sphère sans indice de refraction mais qui peut faire de la réflexion
    - pour l'image 2 une sphère qui a un indice de réfraction mais qui ne peut pas faire de réflexion
    - pour l'image 3 une sphère qui a les deux"""
    image9 = cameraTP3.render_scene_reflection([sphere] + planes, light)
    save_image_to_file(image9, "image9.png")
    
    image10 = cameraTP3.render_scene_refraction([sphere] + planes, light)
    save_image_to_file(image10, "image10.png")
    
    image11 = cameraTP3.render_scene_fresnel([sphere] + planes, light)
    save_image_to_file(image11, "image11.png")
    #On ajoute des objets pour faire l'image 4 du TP3
    s = Sphere((0, 0, 4), 1, (1, 1, 1))
    s1 = Sphere((0, 0, 2), 1, (1.0, 1.0, 1.0), 1.0, True)
    s2 = Sphere((-2, 0, 2), 0.5, (0.5, 0.5, 0.5), 1.33, True)
    s3 = Sphere((2, 0, 2), 0.5, (1.0, 1.0, 1.0), 0.0, True)
    image12 = cameraTP3.render_scene_fresnel([s, s1, s2, s3] + planes, light)
    save_image_to_file(image12, "image12.png")

if __name__=="__main__":
    generate_images_TP1(sphere, planes_TP1)
    generate_images_TP2(sphere, planes_TP1, planes_TP2, light)
    generate_images_TP3(sphereTP3, planes_TP3, light)
