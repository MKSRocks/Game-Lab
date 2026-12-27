#pragma once
#include "CoreMinimal.h"
#include "AIController.h"
#include "TimerManager.h"
#include "SentinelController.generated.h"

UCLASS(Blueprintable)
class ASentinelController : public AAIController
{
    GENERATED_BODY()
protected:
    virtual void OnPossess(APawn* InPawn) override;
    virtual void OnUnPossess() override;
    UFUNCTION(BlueprintImplementableEvent, Category="Combat")
    void Strike(APawn* Victim);
private:
    void Think();
    FVector Home;
    FTimerHandle Brain;
    double ReadyAt = 0;
};
