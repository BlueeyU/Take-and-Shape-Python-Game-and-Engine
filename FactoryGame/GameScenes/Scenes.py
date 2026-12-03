from Core.EngineContext import EngineContext
from ECS.System import CharacterMovementSystem, CollisionSystem, ScriptSystem
from Engine.Core.Scenes import Scene
from Inputs.InputManager import Key
from Inputs.InputManager import MouseButton
from Inputs.InputManager import InputAction
from Engine.Core.Scripts import PlayerScript

from Engine.ECS.System import MovementSystem, RenderingSystem
from Engine.ECS.SystemManager import SystemType

#==================================================#

from Engine.ECS import Component
from Engine.Math import Math

TransformComponent = Component.Transform
ColliderComponent = Component.Collider
SpriteComponent = Component.Sprite
ScriptComponent = Component.Script
VelocityComponent = Component.Velocity
AccelerationComponent = Component.Acceleration
SpeedComponent = Component.Speed
PlayerCharacter = Component.PlayerCharacter

Vec2 = Math.Vector2
Degree = Math.Degrees

#==================================================#

class MainMenuScene(Scene):
    def __post_init__(self):
        self.EngineContext = None

    def defineAttributes(self, enginecontext: EngineContext):
        self.EngineContext = enginecontext

    def onStart(self):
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

        #self.SystemManager.addSystem(
        #    CharacterMovementSystem(self.EngineContext, self),
        #    SystemType.PHYSICS
        #)

        self.SystemManager.addSystem(
            CollisionSystem(self.EngineContext, self),
            SystemType.PHYSICS
        )

        self.SystemManager.addSystem(
            ScriptSystem(self.EngineContext, self),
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

        playerScript = PlayerScript()
        player = self.addEntityAtRuntime(
            TransformComponent(Vec2(0, 0), Degree(0), scale=1),
            VelocityComponent(Vec2(0, 0)),
            ColliderComponent(100, 100),
            SpriteComponent(playersprite),
            SpeedComponent(10000),
            PlayerCharacter(),
            ScriptComponent(
                [
                    playerScript
                ]
            )
        )

        playerScript.register(player, self.EngineContext, self)

        self.SpatialGrid.build(self.ComponentManager, self.EngineContext.AssetManager)

    def onStop(self):
        print("MainMenuScene Ended")
