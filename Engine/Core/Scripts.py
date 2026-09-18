from Core.EngineContext import EngineContext
from Core.Scenes import Scene
from Engine.Inputs.InputManager import InputAction
from Engine.ECS import Component

class Script:
    def __init__(self, entityID):
        self.entityID: int = entityID
        pass

    def _onStart(self, enginecontext: EngineContext, scene: Scene):
        pass

    def _onEnd(self, enginecontext: EngineContext, scene: Scene):
        pass

    def _tick(self, enginecontext: EngineContext, scene: Scene): # Ticks at the current Framerate, can use Transform, Velocity, Acceleration, Collider and Sprite
        pass

    def _physicsTick(self, enginecontext: EngineContext, scene: Scene): # Ticks at the physics Tickrate, can use Transform, Velocity, Acceleration, Collider and Sprite
        pass

    def _specialTick(self, enginecontext: EngineContext, scene: Scene): # Ticks at a custom Tickrate, can use every Component but is lesser performing
        pass

    def _onEvent(self, enginecontext: EngineContext, scene: Scene):
        pass

    def _trigger(self, enginecontext: EngineContext, scene: Scene):
        pass

    def _onDestroy(self, enginecontext: EngineContext, scene: Scene):
        pass


class PlayerScript(Script):
    def __init__(self, entityID):
        super().__init__(entityID)

    def _physicsTick(self, enginecontext: EngineContext, scene: Scene):
        ComponentManager = scene.ComponentManager
        transform, velocity, speed = ComponentManager.getComponent(
            self.entityID,
            Component.Transform, Component.Velocity, Component.Speed
        )

        axis = enginecontext.InputManager.Axis2D(
            InputAction.MoveLeft, InputAction.MoveRight,
            InputAction.MoveForward, InputAction.MoveBackward
        )


        velocity.x = axis[0] * speed
        velocity.y = axis[1] * speed
