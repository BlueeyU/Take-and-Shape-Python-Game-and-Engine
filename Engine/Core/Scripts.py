from Core.EngineContext import EngineContext
from Core.Scenes import Scene
from Inputs.InputManager import InputAction
from Engine.ECS import Component

from Engine.Math import Math as math
vec2 = math.Vector2

class Script:
    def __init__(self):
        self.entityID: int | None = None
        self.EngineContext: EngineContext | None = None
        self.Scene: Scene | None = None

        self.registrated: bool = False

    def register(self, entityID: int, enginecontext: EngineContext, scene: Scene):
        if not self.registrated:
            self.entityID = entityID
            self.EngineContext = enginecontext
            self.Scene = scene

            self.registrated = True
        else:
            raise Exception("Entity already registered")

    def onStart(self):
        pass

    def onEnd(self):
        pass

    def onEvent(self):
        pass

    def onTrigger(self):
        pass

    def onDestroy(self):
        pass

    def execute(self):
        pass

class PlayerScript(Script):
    def execute(self):
        if self.Scene is not None:
            scene: Scene = self.Scene
        else:
            raise Exception("Scene not a Scene")

        if self.EngineContext is not None:
            enginecontext: EngineContext  = self.EngineContext
        else:
            raise Exception("EngineContext not an EngineContext")

        if self.entityID is not None:
            entityID: int  = self.entityID
        else:
            raise Exception("EntityID not an Integer")

        ComponentManager = scene.ComponentManager
        transform, velocity, speed = ComponentManager.getComponent(
            entityID,
            Component.Transform, Component.Velocity, Component.Speed
        )

        self.Scene.Camera.position = vec2(transform.position.x - self.EngineContext.RenderContext.Display.width / 2, transform.position.y - self.EngineContext.RenderContext.Display.height / 2)

        axis = enginecontext.InputManager.Axis2D(
            InputAction.MoveLeft, InputAction.MoveRight,
            InputAction.MoveForward, InputAction.MoveBackward
        )

        velocity.velocity.x = axis[0] * speed.speed
        velocity.velocity.y = axis[1] * speed.speed
