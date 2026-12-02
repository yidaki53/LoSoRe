using UnityEngine;
using CascadeZero.Gameplay.Grid;

namespace CascadeZero.ScriptableObjects
{
    /// <summary>
    /// Physics properties for each tile type. Configured per-tile-type via ScriptableObject.
    /// </summary>
    [CreateAssetMenu(fileName = "TilePhysics_", menuName = "CascadeZero/Tile Physics", order = 1)]
    public class TilePhysics : ScriptableObject
    {
        [Header("Identity")]
        public TileType type;
        public string displayName;
        public Sprite icon;

        [Header("Physical Properties")]
        [Range(0.1f, 10f)] public float mass = 1f;
        [Range(0f, 1f)] public float friction = 0.3f;
        [Range(0f, 1f)] public float bounciness = 0f;

        [Header("Special Behaviors")]
        public bool crushesBelow = false;
        public float explodeRadius = 0f;
        public float delayMin = 0f;
        public float delayMax = 0f;
        public bool directional = false;
        public bool magnetic = false;
        public bool phaseShift = false;
        public bool splitsChain = false;
        public Vector2Int? teleportTarget = null;
        public float growTime = 0f;
        public bool ridable = false;

        [Header("Visual")]
        public GameObject prefab;
        public ParticleSystem toppleParticles;
        public AudioClip toppleSound;

        /// <summary>
        /// Get the delay for this tile (random between min/max if different).
        /// </summary>
        public float GetDelay(System.Random rng)
        {
            if (delayMax <= delayMin) return delayMin;
            return delayMin + (float)rng.NextDouble() * (delayMax - delayMin);
        }

        /// <summary>
        /// Validate that this tile physics configuration is consistent.
        /// </summary>
        public bool Validate(out string error)
        {
            error = "";
            if (type == TileType.None) { error = "Tile type cannot be None"; return false; }
            if (mass <= 0) { error = "Mass must be positive"; return false; }
            if (friction < 0 || friction > 1) { error = "Friction must be 0-1"; return false; }
            if (bounciness < 0 || bounciness > 1) { error = "Bounciness must be 0-1"; return false; }
            if (explodeRadius < 0) { error = "Explode radius cannot be negative"; return false; }
            if (delayMin < 0 || delayMax < 0) { error = "Delays cannot be negative"; return false; }
            if (growTime < 0) { error = "Grow time cannot be negative"; return false; }
            return true;
        }
    }
}