from pyglm import glm
import numpy as np
from PIL import Image
from math import tan
from random import random

from classes.ray import Ray


class Camera():
    """Représente une caméra, la caméra de la scène. 
    Pour chaque pixel, elle génère un rayon, puis elle construit l'image"""
    fov_y = 1
    screen_height = 0
    screen_width = 0
    position = [0,0,0]
    up_vector = [0,1,0]
    eye_to_world_matrix = glm.mat4x4()

    def __init__(self, fov_y, screen_height, screen_width, position, target) -> None:
        self.position = position
        self.fov_y = glm.radians(fov_y)
        self.screen_height = screen_height
        self.screen_width = screen_width
        view_matrix = glm.lookAt(position, target, self.up_vector)
        self.eye_to_world_matrix = glm.inverse(view_matrix)

    def render_image(self):
        """Correspond à l'image 1 du TP1. 
        Renvoie une image dégradée : rouge en fonction de l'abscisse, vert selon l'ordonnée, et bleu à zéro"""
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                image[y, x] = (x / self.screen_width, y / self.screen_height, 0)
        return image

    def render_image_rays(self):
        """Correspond à l'image 2 du TP1. 
        Renvoie une image dont la couleur d'un pixel dépend de la direction de son rayon"""
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)
                image[y, x] = (np.array(ray.direction) + 1.0) * 0.7
        return image


    def render_scene(self, objects):
        """Correspond aux images 3 et 4 du TP1. Lance un rayon par pixel et renvoie l'image de la scène. 
        Le pixel prend la couleur de l'objet le plus proche touché par le rayon, ou gris si rien n'est touché. 
        Pour ne garder que l'objet le plus proche, on diminue t_max à chaque objet touché"""
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)
                color = glm.vec3(0.5, 0.5, 0.5)
                t_max = 1000.0
                for obj in objects:
                    t = obj.hit(ray, 0.001, t_max)
                    if t is not None:
                        t_max = t
                        hit_point = ray.origin + t * ray.direction
                        color = obj.getColor(hit_point)
                image[y, x] = color
        return image

    def render_scene_anti_aliasing(self, objects):
        """Correspond à l'image 1 du TP2. On réalise l'anti-aliasing en lançant 16 rayons décalés au hasard sur le pixel, et on fait une moyenne."""
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                final_color=glm.vec3(0, 0, 0)
                for _ in range(16):
                    offset_x = random()-0.5
                    offset_y = random()-0.5
                    ray = self.generateRay(x+offset_x, y+offset_y)
                    color = glm.vec3(0.5, 0.5, 0.5)
                    t_max = 1000.0
                    for obj in objects:
                        t = obj.hit(ray, 0.001, t_max)
                        if t is not None:
                            t_max = t
                            hit_point = ray.origin + t * ray.direction
                            color = obj.getColor(hit_point)
                    final_color+=color
                image[y, x] = final_color/16
        return image

    def render_scene_light(self, objects, light):
        """Correspond à l'image 3 du TP2. 
        On applique Lambert : on multiplie la couleur par le cosinus de l'angle entre la normale et la direction de la lumière"""
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)
                color = glm.vec3(0.5, 0.5, 0.5)
                t_max = 1000.0
                for obj in objects:
                    t = obj.hit(ray, 0.001, t_max)
                    if t is not None:
                        t_max = t
                        hit_point = ray.origin + t * ray.direction
                        dl = glm.normalize(glm.vec3(light-hit_point))
                        cos = glm.dot(dl, obj.getNormal(hit_point))
                        color = obj.getColor(hit_point)*cos
                image[y, x] = color
        return image


    def render_scene_shadows(self, objects, light):
        """Correspond à l'image 4 du TP2. Un rayon part du point d'impact vers la lumière, et s'il touche un objet avant d'atteindre la lumière, 
        le pixel est noir. """
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)    
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)
                color = glm.vec3(0.5, 0.5, 0.5)
                t_max = 1000.0
                hit_object = None
                for obj in objects:
                    t = obj.hit(ray, 0.001, t_max)
                    if t is not None:
                        t_max = t
                        hit_object = obj            
                if hit_object is not None:
                    hit_point = ray.origin + t_max * ray.direction
                    normal = hit_object.getNormal(hit_point)                
                    light_vector = glm.vec3(light - hit_point)
                    light_distance = glm.length(light_vector)
                    dl = glm.normalize(light_vector)                
                    shadow_ray = Ray(hit_point, dl)                
                    in_shadow = False
                    for obj in objects:
                        if obj.hit(shadow_ray, 0.001, light_distance) is not None:
                            in_shadow = True
                            break                
                    if in_shadow:
                        color = glm.vec3(0.0, 0.0, 0.0)
                    else:
                        cos = glm.dot(dl, normal)
                        color = hit_object.getColor(hit_point) * cos                    
                image[y, x] = color        
        return image

    def render_scene_phong(self, objects, light, ka, kd, ks, n):
        """Correspond à l'image 5 du TP2. Renvoie l'image de la scène qui applique le modèle de Phong. 
        La couleur dépend des composantes ambiante ka, diffuse kd et spéculaire ks et n. 
        Pour suivre le sujet, les ombres portées sont noires. Une face opposée à la lumière garde la composante ambiante (rôle du if cos>0) """
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)    
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)
                color = glm.vec3(0.5, 0.5, 0.5)
                t_max = 1000.0
                hit_object = None
                for obj in objects:
                    t = obj.hit(ray, 0.001, t_max)
                    if t is not None:
                        t_max = t
                        hit_object = obj            
                if hit_object is not None:
                    hit_point = ray.origin + t_max * ray.direction
                    normal = hit_object.getNormal(hit_point)                
                    light_vector = glm.vec3(light - hit_point)
                    light_distance = glm.length(light_vector)
                    dl = glm.normalize(light_vector) 
                    cos = glm.dot(dl, normal)
                    intensity = ka
                    if cos>0:
                        shadow_ray = Ray(hit_point, dl)                
                        in_shadow = False
                        for obj in objects:
                            if obj.hit(shadow_ray, 0.001, light_distance) is not None:
                                in_shadow = True
                                break                
                        if in_shadow:
                            intensity = 0
                        else:
                            reflection = 2 * cos * normal - dl
                            diffuse = kd * cos
                            specular = ks * max(0, glm.dot(reflection, -ray.direction))**n
                            intensity = ka + diffuse + specular
                    color = hit_object.getColor(hit_point) * intensity                
                image[y, x] = color        
        return image
    
    def generateRay(self, pixel_x, pixel_y):
        """Renvoie le rayon qui part de la caméra et se dirige vers le centre du pixel donné (pixel_x, pixel_y). 
        Les calculs viennent du CM."""
        ray_origin = glm.vec3(self.position)
        px_norm = (pixel_x+0.5)/self.screen_width
        py_norm = (pixel_y+0.5)/self.screen_height
        pex = 2*px_norm -1
        pey = 1-2*py_norm
        pcx = pex * self.screen_width / self.screen_height * tan(self.fov_y/2)
        pcy = pey * tan(self.fov_y/2)
        camera_point = glm.vec4(pcx, pcy, -1.0, 1.0)
        world_point = glm.vec3(self.eye_to_world_matrix * camera_point)
        direction = glm.normalize(world_point - ray_origin)
        return Ray(ray_origin, direction)

    def render_scene_reflection(self, objects, light):
        """Correspond à l'image 1 du TP3. C'est une image avec de la réflexion (sur la sphère). 
        Pour chaque pixel, elle appelle une fonction récursive qui détermine la couleur du pixel, dont le nombre maximal de rebonds est fixé à 5."""
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)    
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)                             
                image[y, x] = self.trace_reflection(ray, objects, light, 5)   
        return image

    def trace_reflection(self, ray, objects, light, depth):
        """Fonction récursive qui renvoie la couleur vue par un rayon.
        Si l'objet touché est réflechissant, on relance un rayon dans la direction réfléchie, sinon on fait Lambert. 
        depth est le nombre de rebonds restants, limité à 5. Une fois à 0, on renvoie du noir pour limiter la récursion"""
        if depth==0:
            return glm.vec3(0, 0, 0)
        t_max = 1000.0
        hit_object = None
        for obj in objects:
            t = obj.hit(ray, 0.001, t_max)
            if t is not None:
                t_max = t
                hit_object = obj            
        if hit_object is None:
            return glm.vec3(0.5, 0.5, 0.5)
        hit_point = ray.origin + t_max * ray.direction
        normal = hit_object.getNormal(hit_point)  
        if hit_object.reflective:
            dir = glm.reflect(ray.direction, normal)
            new_ray = Ray(hit_point, dir)
            return self.trace_reflection(new_ray, objects, light, depth-1) * hit_object.getColor(hit_point)
        else:
            dl = glm.normalize(glm.vec3(light-hit_point))
            cos = max(0, glm.dot(dl, hit_object.getNormal(hit_point)))
            return hit_object.getColor(hit_point)*cos

    def render_scene_refraction(self, objects, light):
        """Correspond à l'image 2 du TP3. C'est une image avec de la réfraction (sur la sphère). 
        Pour chaque pixel, elle appelle une fonction récursive qui détermine la couleur du pixel, dont le nombre maximal de rebonds est fixé à 5."""
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)    
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)                             
                image[y, x] = self.trace_refraction(ray, objects, light, 5)   
        return image

    def trace_refraction(self, ray, objects, light, depth):
        """Fonction récursive qui renvoie la couleur vue par un rayon.
        Si l'objet touché a un indice de réfraction, on relance un rayon dans la direction réfractée, sinon on fait Lambert. 
        Le ratio et la normale sont inversés quand le rayon sort de l'objet.
        0.001 est devenu 0.00001 dans obj.hit et dans le décalage du nouveau rayon, pour éviter un point noir au milieu de la sphère."""
        if depth==0:
            return glm.vec3(0, 0, 0)
        t_max = 1000.0
        hit_object = None
        for obj in objects:
            t = obj.hit(ray, 0.00001, t_max)
            if t is not None:
                t_max = t
                hit_object = obj            
        if hit_object is None:
            return glm.vec3(0.5, 0.5, 0.5)
        hit_point = ray.origin + t_max * ray.direction
        normal = hit_object.getNormal(hit_point)  
        if hit_object.refractive_index is not None:
            dot = glm.dot(ray.direction, normal)
            if dot < 0:
                ratio = 1 / hit_object.refractive_index
            else:
                ratio = hit_object.refractive_index
                normal = -normal
            dir = glm.refract(ray.direction, normal, ratio)
            new_ray = Ray(hit_point - normal*0.00001, dir)
            return self.trace_refraction(new_ray, objects, light, depth-1) * hit_object.getColor(hit_point)
        else:
            dl = glm.normalize(glm.vec3(light-hit_point))
            cos = max(0, glm.dot(dl, hit_object.getNormal(hit_point)))
            return hit_object.getColor(hit_point)*cos


    def render_scene_fresnel(self, objects, light):
        """Correspond à l'image 3 et 4 du TP3. C'est une image avec de la réfraction et de la réflexion. 
        Pour chaque pixel, elle appelle une fonction récursive qui détermine la couleur du pixel, dont le nombre maximal de rebonds est fixé à 5."""
        image = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.float32)    
        for y in range(self.screen_height):
            for x in range(self.screen_width):
                ray = self.generateRay(x, y)                             
                image[y, x] = self.trace_fresnel(ray, objects, light, 5)   
        return image
    
    def trace_fresnel(self, ray, objects, light, depth):
        """Fonction récursive qui renvoie la couleur vue par un rayon.
        Si l'objet touché a un indice de réfraction et qu'il est réfléchissant, on relance un rayon réfracté, et un rayon réflechi, sinon on fait Lambert. 
        Les deux couleurs obtenues sont assemblées avec les coefficients de l'approximation de Schlick 
        Comme pour trace_refraction, on utilise 0.00001 pour éviter un point noir au milieu de la sphère
        Pour pouvoir générer l'image 4 du TP3, les ombres ont été ajoutées au Lambert"""
        if depth==0:
            return glm.vec3(0, 0, 0)
        t_max = 1000.0
        hit_object = None
        for obj in objects:
            t = obj.hit(ray, 0.00001, t_max)
            if t is not None:
                t_max = t
                hit_object = obj            
        if hit_object is None:
            return glm.vec3(0.5, 0.5, 0.5)
        hit_point = ray.origin + t_max * ray.direction
        normal = hit_object.getNormal(hit_point)  
        if hit_object.refractive_index is not None and hit_object.reflective:
            if hit_object.refractive_index == 0.0: #Miroir pur, on évite les divisions par 0
                dir = glm.reflect(ray.direction, normal)
                new_ray = Ray(hit_point + normal*0.00001, dir)
                return self.trace_fresnel(new_ray, objects, light, depth-1) * hit_object.getColor(hit_point)
            dot = glm.dot(ray.direction, normal)
            if dot < 0:
                ratio = 1 / hit_object.refractive_index
            else:
                ratio = hit_object.refractive_index
                normal = -normal
            n = hit_object.refractive_index
            R0 = ((1-n)/(1+n))**2
            R = R0 + (1 - R0) * (1-abs(dot))**5
            dir_refract = glm.refract(ray.direction, normal, ratio)
            ray_refract = Ray(hit_point - normal*0.00001, dir_refract)
            dir_reflect = glm.reflect(ray.direction, normal)
            ray_reflect = Ray(hit_point + normal*0.00001, dir_reflect)
            color_reflect = self.trace_fresnel(ray_reflect, objects, light, depth-1)
            color_refract = self.trace_fresnel(ray_refract, objects, light, depth-1)
            return (R * color_reflect + (1-R) * color_refract) * hit_object.getColor(hit_point)
        else:
            light_vector = glm.vec3(light - hit_point)
            light_distance = glm.length(light_vector)
            dl = glm.normalize(light_vector)
            cos = max(0, glm.dot(dl, normal))
            if cos > 0:
                shadow_ray = Ray(hit_point, dl)
                for obj in objects:
                    if obj.refractive_index is None and obj.hit(shadow_ray, 0.001, light_distance) is not None:
                        cos = 0.2 #correspond à ka = 0.2, mesuré avec le jaune de l'image donnée avec une pipette car il reste que l'ambiante dans l'ombre
                        break
            return hit_object.getColor(hit_point)*cos

        