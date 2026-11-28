using System;
using Ship_Game.Gameplay;

namespace Ship_Game.Ships
{
    // One resolved damage tick, as the module saw it. Weapon is null for a
    // module explosion or any other source that is not a weapon.
    public readonly struct CombatDamageEvent
    {
        public readonly Ship Attacker;
        public readonly Ship Victim;
        public readonly ShipModule VictimModule;
        public readonly Weapon Weapon;
        public readonly Projectile Projectile;
        public readonly bool HitShields;
        public readonly bool Deflected;
        public readonly bool ModuleExplosion;
        public readonly float RawDamage;
        public readonly float ModifiedDamage;
        public readonly float AbsorbedDamage;
        public readonly float Remainder;
        public readonly float ModuleHealthAfter;
        public readonly float ShieldPowerAfter;

        public CombatDamageEvent(GameObject source, ShipModule victim,
                                 float rawDamage, float modifiedDamage,
                                 float absorbedDamage, float remainder,
                                 bool hitShields, bool deflected, bool moduleExplosion)
        {
            Projectile = source as Projectile;
            Weapon = Projectile?.Weapon;
            Attacker = source as Ship ?? Projectile?.Owner;
            Victim = victim.GetParent();
            VictimModule = victim;
            RawDamage = rawDamage;
            ModifiedDamage = modifiedDamage;
            AbsorbedDamage = absorbedDamage;
            Remainder = remainder;
            HitShields = hitShields;
            Deflected = deflected;
            ModuleExplosion = moduleExplosion;
            ModuleHealthAfter = victim.Health;
            ShieldPowerAfter = victim.ShieldPower;
        }
    }

    /// <summary>
    /// Opt-in hooks for headless combat measurement. Nothing in normal play sets
    /// these, so every call site is a null check and allocates nothing.
    /// </summary>
    public static class CombatTelemetry
    {
        public static Action<CombatDamageEvent> OnDamage;
        public static Action<Weapon, Projectile> OnProjectileSpawned;
        public static Action<ShipModule, GameObject, bool> OnModuleDestroyed;
    }
}
