from Core.EngineContext import EngineContext
from ECS.System import CharacterMovementSystem, CollisionSystem
from Engine.Core.Scenes import Scene
from Engine.Inputs.InputManager import Key, MouseButton, InputAction

from Engine.ECS.System import MovementSystem, RenderingSystem
from Engine.ECS.SystemManager import SystemType

#==================================================#

from Engine.ECS import Component
from Engine.Math import Math

TransformComponent = Component.Transform
ColliderComponent = Component.Collider
SpriteComponent = Component.Sprite
VelocityComponent = Component.Velocity
AccelerationComponent = Component.Acceleration
SpeedComponent = Component.Speed
PlayerCharacter = Component.PlayerCharacter

Vec2 = Math.Vector2
Degree = Math.Degrees

#==================================================#

class MainMenuScene(Scene):
    def _defineAttributes(self, enginecontext: EngineContext):
        self.EngineContext = enginecontext

    def _onStart(self):
        assets = self.EngineContext.AssetManager.Registry
        loader = self.EngineContext.AssetManager.Loader
        playersprite = assets.registerTexture("playersprite", "engineer_1.png")
        loader.loadTexture(playersprite)

        print("MainMenuScene Started")

        self.SystemManager.addSystem(
            MovementSystem(self.EngineContext, self),
            SystemType.PHYSICS
        )

        self.SystemManager.addSystem(
            RenderingSystem(self.EngineContext, self),
            SystemType.RENDERING
        )

        self.SystemManager.addSystem(
            CharacterMovementSystem(self.EngineContext, self),
            SystemType.PHYSICS
        )

        self.SystemManager.addSystem(
            CollisionSystem(self.EngineContext, self),
            SystemType.PHYSICS
        )

        self.EngineContext.InputManager.ActionBind(
            InputAction.MoveForward,
            Key.W
        )

        self.EngineContext.InputManager.ActionBind(
            InputAction.MoveLeft,
            Key.A
        )

        self.EngineContext.InputManager.ActionBind(
            InputAction.MoveBackward,
            Key.S
        )

        self.EngineContext.InputManager.ActionBind(
            InputAction.MoveRight,
            Key.D
        )

        self.addEntityToQueue(
            TransformComponent(Vec2(0, 0), Degree(0), scale = 1),
            ColliderComponent(100, 100),
            SpriteComponent(playersprite)
        )

        player = self.EntityManager.createEntity()
        self.ComponentManager.addComponents(player,
            TransformComponent(Vec2(0, 0), Degree(0), scale = 1),
            VelocityComponent(Vec2(0, 0)),
            ColliderComponent(100, 100),
            SpriteComponent(playersprite),
            SpeedComponent(100),
            PlayerCharacter()
        )

    def _onStop(self):
        print("MainMenuScene Ended")
