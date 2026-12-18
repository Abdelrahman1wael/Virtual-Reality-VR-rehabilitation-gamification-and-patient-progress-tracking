from abc import ABC, abstractmethod


class BaseTherapyModule(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def category(self) -> str: ...

    @property
    @abstractmethod
    def clinical_objective(self) -> str: ...

    @abstractmethod
    def recommended_range_cm(self, difficulty: int) -> float: ...


class ArmTherapyModule(BaseTherapyModule):
    name = "Arm Rehabilitation Module"
    category = "ARM_REACHING"
    clinical_objective = "Virtual reaching, lifting, and shoulder/elbow extension exercises."

    def recommended_range_cm(self, difficulty: int) -> float:
        return 30.0 + (difficulty * 6.0)


class HandCoordinationModule(BaseTherapyModule):
    name = "Hand Coordination Module"
    category = "HAND_COORDINATION"
    clinical_objective = "Virtual object grabbing, holding, and controlled release using hand tracking."

    def recommended_range_cm(self, difficulty: int) -> float:
        return 20.0 + (difficulty * 4.5)


class BalanceTrainingModule(BaseTherapyModule):
    name = "Balance Training Module"
    category = "BALANCE_TRAINING"
    clinical_objective = "Interactive balance and controlled weight-shifting posture activities."

    def recommended_range_cm(self, difficulty: int) -> float:
        return 15.0 + (difficulty * 3.5)


class MovementGameModule(BaseTherapyModule):
    name = "Interactive Movement Game Module"
    category = "MOVEMENT_GAME"
    clinical_objective = "Therapist-selected gamified movement challenges with adjustable difficulty."

    def recommended_range_cm(self, difficulty: int) -> float:
        return 25.0 + (difficulty * 5.5)


MODULE_REGISTRY = {
    "ARM_REACHING": ArmTherapyModule(),
    "HAND_COORDINATION": HandCoordinationModule(),
    "BALANCE_TRAINING": BalanceTrainingModule(),
    "MOVEMENT_GAME": MovementGameModule(),
}
