using System.Collections.Generic;
using UnityEngine;

namespace MKS
{
    [CreateAssetMenu(menuName = "MKS/Gear")]
    public sealed class Gear : ScriptableObject
    {
        public enum Slot { Weapon, Armor, Charm }
        public Slot socket;
        [Min(0)] public int power;
    }
}
