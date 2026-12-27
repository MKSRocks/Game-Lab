using System;
using System.Collections.Generic;
using UnityEngine;
namespace MKS
{
    public sealed class Loadout : MonoBehaviour
    {
        [SerializeField, Min(1)] private int capacity = 8;
        private readonly HashSet<Gear> owned = new HashSet<Gear>();
        private readonly Dictionary<Gear.Slot, Gear> worn = new Dictionary<Gear.Slot, Gear>();
        public event Action Changed;
        public int Power {
            get {
                int total = 0;
                foreach (Gear item in worn.Values) total += item.power;
                return total;
            }
        }
        public bool Collect(Gear item) {
            if (!item || owned.Count >= capacity || !owned.Add(item)) return false;
            Changed?.Invoke();
            return true;
        }
        public bool Equip(Gear item) {
            if (!item || !owned.Contains(item)) return false;
            if (worn.TryGetValue(item.socket, out var old) && old == item) return false;
            worn[item.socket] = item;
            Changed?.Invoke();
            return true;
        }
        public bool Remove(Gear item) {
            if (!item || !owned.Remove(item)) return false;
            if (worn.TryGetValue(item.socket, out var old) && old == item) worn.Remove(item.socket);
            Changed?.Invoke();
            return true;
        }
    }
}
