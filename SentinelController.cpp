#include "SentinelController.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"

void ASentinelController::OnPossess(APawn* InPawn)
{
    Super::OnPossess(InPawn);
    if (!GetPawn()) return;
    Home = GetPawn()->GetActorLocation();
    ReadyAt = 0;
    GetWorldTimerManager().SetTimer(Brain, this, &ASentinelController::Think, 0.25f, true);
}
void ASentinelController::OnUnPossess()
{
    GetWorldTimerManager().ClearTimer(Brain);
    StopMovement();
    ClearFocus(EAIFocusPriority::Gameplay);
    Super::OnUnPossess();
}
void ASentinelController::Think()
{
    APawn* Self = GetPawn();
    if (!Self || !HasAuthority()) return;
    APawn* Target = UGameplayStatics::GetPlayerPawn(this, 0);
    const FVector Here = Self->GetActorLocation();
    if (!Target || Self == Target || FVector::Dist(Home, Target->GetActorLocation()) > 1500 ||
        FVector::Dist(Here, Home) > 1800 || !LineOfSightTo(Target))
    {
        ClearFocus(EAIFocusPriority::Gameplay);
        if (FVector::Dist(Here, Home) > 80) MoveToLocation(Home, 60, false);
        else StopMovement();
        return;
    }
    SetFocus(Target);
    if (FVector::Dist(Here, Target->GetActorLocation()) > 175)
    {
        MoveToActor(Target, 120, false);
        return;
    }
    StopMovement();
    const double Now = GetWorld()->GetTimeSeconds();
    if (Now >= ReadyAt)
    {
        ReadyAt = Now + 1.5;
        Strike(Target);
    }
}
