
from __future__ import annotations
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from Engine.Core.Scenes import Scene
    from Engine.Core.EngineContext import EngineContext

from Engine.Math import Math as math
from Engine.ECS import Component
from Engine.Inputs.InputManager import InputAction

vec2 = math.Vector2

import pygame

@dataclass
class System:
    EngineContext: EngineContext
    Scene: Scene

class MovementSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        display = self.EngineContext.RenderContext.Display
        camera = self.Scene.Camera
        cameraPosition = vec2(camera.position.x, camera.position.y)

        nearestEntities = self.Scene.SpatialGrid.nearestEntities(
            cameraPosition - vec2(display.width / 2, display.height / 2),
            cameraPosition + vec2(display.width * 1.5, display.height * 1.5)
        )

        entities = self.Scene.ComponentManager.queryNearestEntities(
            nearestEntities,
            Component.Transform, Component.Velocity
        )

        colliderEntities = self.Scene.ComponentManager.queryNearestEntities(
            nearestEntities,
            Component.Collider
        )

        for entity in entities:
            transform, velocity = self.Scene.ComponentManager.getComponent(
                entity,
                Component.Transform, Component.Velocity
            )

            transform.position.x += velocity.velocity.x * self.EngineContext.Time.deltaTime
            transform.position.y += velocity.velocity.y * self.EngineContext.Time.deltaTime

            if entity in colliderEntities:
                collider = self.Scene.ComponentManager.getComponent(
                    entity,
                Component.Collider
                )

                self.Scene.SpatialGrid.update(
                    entity,
                    transform.position,
                    vec2(collider.width, collider.height))

            else:
                self.Scene.SpatialGrid.update(
                    entity,
                    transform.position)

class AccelerationSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        display = self.EngineContext.RenderContext.Display
        camera = self.Scene.Camera
        cameraPosition = vec2(camera.position.x, camera.position.y)

        nearestEntities = self.Scene.SpatialGrid.nearestEntities(
            cameraPosition - vec2(display.width / 2, display.height / 2),
            cameraPosition + vec2(display.width * 1.5, display.height * 1.5)
        )

        entities = self.Scene.ComponentManager.queryNearestEntities(
            nearestEntities,
            Component.Velocity, Component.Acceleration
        )

        for entity in entities:
            velocity, acceleration = self.Scene.ComponentManager.getComponent(
                entity,
                Component.Velocity, Component.Acceleration
            )

            velocity.velocity += acceleration.acceleration * self.EngineContext.Time.deltaTime

class CharacterMovementSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        ComponentManager = self.Scene.ComponentManager

        playerCharacter = ComponentManager.query(
            Component.PlayerCharacter
        )

        for player in playerCharacter:

            transform, velocity, speed = ComponentManager.getComponent(
                player,
                Component.Transform, Component.Velocity, Component.Speed
            )

            axis = self.EngineContext.InputManager.Axis2D(
                InputAction.MoveLeft, InputAction.MoveRight,
                InputAction.MoveForward, InputAction.MoveBackward
            )

            velocity.x = axis[0] * speed.speed
            velocity.y = axis[1] * speed.speed

class CollisionSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        display = self.EngineContext.RenderContext.Display
        camera = self.Scene.Camera
        cameraPosition = vec2(camera.position.x, camera.position.y)

        nearestEntities = self.Scene.SpatialGrid.nearestEntities(
            cameraPosition - vec2(display.width / 2, display.height / 2),
            cameraPosition + vec2(display.width * 1.5, display.height * 1.5)
        )

        entities = list(
            self.Scene.ComponentManager.queryNearestEntities(
                nearestEntities,
                Component.Transform, Component.Collider
            )
        )

        velocityEntities = set(
            self.Scene.ComponentManager.queryNearestEntities(
                nearestEntities,
                Component.Velocity
            )
        )

        for entityA in entities:

            transformA, colliderA = self.Scene.ComponentManager.getComponent(
                entityA,
                Component.Transform, Component.Collider
            )

            nearestEntities = self.Scene.SpatialGrid.nearestEntities(
                transformA.position,
                vec2(colliderA.width,
                     colliderA.height)
            )

            neighbouringEntities = list(
            self.Scene.ComponentManager.queryNearestEntities(
                nearestEntities,
                Component.Transform, Component.Collider
                )
            )

            neighbouringVelocityEntities = list(
            self.Scene.ComponentManager.queryNearestEntities(
                nearestEntities,
                Component.Velocity
                )
            )

            for entityB in neighbouringEntities:

                if entityA >= entityB:
                    continue

                if entityA not in velocityEntities and entityB not in neighbouringVelocityEntities:
                    continue

                transformB, colliderB = self.Scene.ComponentManager.getComponent(
                    entityB,
                    Component.Transform, Component.Collider
                )

                RectA = math.Rect(
                    transformA.position.x, transformA.position.x + colliderA.width,
                    transformA.position.y, transformA.position.y + colliderA.height
                )

                RectB = math.Rect(
                    transformB.position.x, transformB.position.x + colliderB.width,
                    transformB.position.y, transformB.position.y + colliderB.height
                )

                if self.IfCollision(RectA, RectB):
                    if entityA in velocityEntities and entityB in neighbouringVelocityEntities:
                        self.DynamicCollision(RectA, RectB, transformA, transformB, entityA, entityB)

                    elif entityA in velocityEntities and entityB not in neighbouringVelocityEntities:
                        self.StaticCollision(RectA, RectB, transformA, entityA)

                    elif entityA not in velocityEntities and entityB in neighbouringVelocityEntities:
                        self.StaticCollision(RectB, RectA, transformB, entityB)

    def StaticCollision(self, movingRectA: math.Rect, staticRectB: math.Rect, transformA, entityA: int):
        velocity = self.Scene.ComponentManager.getComponent(
            entityA,
            Component.Velocity
        )

        overlapX = (min(movingRectA.right, staticRectB.right) -
            max(movingRectA.left, staticRectB.left)
        )

        overlapY = (min(movingRectA.bottom, staticRectB.bottom) -
            max(movingRectA.top, staticRectB.top)
        )

        if overlapX > overlapY:
            if movingRectA.centerX > staticRectB.centerX:
                transformA.position.x += overlapX
            else:
                transformA.position.x -= overlapX
            velocity.velocity.x *= -0.95
        else:
            if movingRectA.centerX > staticRectB.centerX:
                transformA.position.y += overlapY
            else:
                transformA.position.y -= overlapY
            velocity.velocity.y *= -0.95

    def DynamicCollision(self, movingRectA: math.Rect, movingRectB: math.Rect, transformA, transformB, entityA: int, entityB: int):
        velocityA = self.Scene.ComponentManager.getComponent(
            entityA,
            Component.Velocity
        )

        velocityB = self.Scene.ComponentManager.getComponent(
            entityB,
            Component.Velocity
        )

        overlapX = (min(movingRectA.right, movingRectB.right) -
            max(movingRectA.left, movingRectB.left)
        )

        overlapY = (min(movingRectA.bottom, movingRectB.bottom) -
            max(movingRectA.top, movingRectB.top)
        )

        if overlapX > overlapY:
            if movingRectA.centerX > movingRectB.centerX:
                transformA.position.x += overlapX / 2
                transformB.position.x -= overlapX / 2
            else:
                transformA.position.x -= overlapX / 2
                transformB.position.x += overlapX / 2
            velocityA.velocity.x, velocityB.velocity.x = velocityB.velocity.x * 0.95, velocityA.velocity.x * 0.95
        else:
            if movingRectA.centerY > movingRectB.centerY:
                transformA.position.y += overlapY / 2
                transformB.position.y -= overlapY / 2
            else:
                transformA.position.y -= overlapY / 2
                transformB.position.y += overlapY / 2
            velocityA.velocity.y, velocityB.velocity.y = velocityB.velocity.y * 0.95, velocityA.velocity.y * 0.95

    @staticmethod
    def IfCollision(rectA: math.Rect, rectB: math.Rect):
        if (rectA.right > rectB.left and rectA.left < rectB.right)\
            and (rectA.bottom > rectB.top and rectA.top < rectB.bottom):
                return True
        return False

class RenderingSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        display = self.EngineContext.RenderContext.Display
        camera = self.Scene.Camera
        assets = self.EngineContext.AssetManager.Access
        cameraPosition = vec2(camera.position.x, camera.position.y)

        nearestEntities = self.Scene.SpatialGrid.nearestEntities(
            (cameraPosition - vec2(display.width / 2, display.height / 2)),
            (cameraPosition + vec2(display.width * 1.5, display.height * 1.5))
        )

        entities = list(
            self.Scene.ComponentManager.queryNearestEntities(
                nearestEntities,
                Component.Transform, Component.Sprite
            )
        )

        batch = []

        for entity in entities:
            transform, sprite = self.Scene.ComponentManager.getComponent(
                entity,
                Component.Transform, Component.Sprite
            )

            position = transform.position
            rotation = transform.rotation.degree
            scale = transform.scale

            plaintexture = assets.getTexture(sprite.textureName)

            texture = pygame.transform.rotate(plaintexture, rotation)
            texture = pygame.transform.smoothscale(
                texture,
                (
                    int(texture.width * scale),
                    int(texture.height * scale)
                )
            )

            batch.append(
                (texture,
                    (position.x - camera.position.x,
                    position.y - camera.position.y
                    )
                )
            )

        display.blits(batch)

class CameraSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        pass

class AnimationSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        pass

class LifetimeSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        pass

class DamageSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def update(self):
        pass

class ScriptSystem(System):
    def __init__(self, enginecontext: EngineContext, scene: Scene):
        super().__init__(enginecontext, scene)

    def setupScripts(self):
        entities = list(
            self.Scene.ComponentManager.query(
                Component.Script
            )
        )

        for entity in entities:
            script = self.Scene.ComponentManager.getComponent(
                entity,
                Component.Script
            )

            script.onStart()

    def update(self):
        entities = list(
            self.Scene.ComponentManager.query(
                Component.Script
            )
        )

        for entity in entities:
            script = self.Scene.ComponentManager.getComponent(
                entity,
                Component.Script
            ).script

            for executable in script:

                executable.execute()