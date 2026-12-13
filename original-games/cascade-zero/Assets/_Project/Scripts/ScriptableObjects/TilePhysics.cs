using UnityEngine;
using CascadeZero.Gameplay.Grid;

namespace CascadeZero.ScriptableObjects
{
    /// <summary>
    /// Physics properties for a Resonance Tile type.
    /// These define how tiles behave when toppled.
    /// </summary>
    [CreateAssetMenu(fileName = "New Tile Physics", menuName = "Cascade Zero/Tile Physics", order = 1)]
    public class TilePhysics : ScriptableObject
    {
        [Header("Identity")]
        public TileType type;

        [Header("Physics")]
        [Range(0.5f, 5f)] public float mass = 1f;           // Weight affects cascade force
        [Range(0f, 1f)] public float friction = 0.3f;       // Resistance to sliding
        [Range(0f, 1f)] public float bounciness = 0f;       // How much it bounces when falling

        [Header("Special Behaviors")]
        public bool crushesBelow = false;                   // Anchor: crushes tiles below
        public float explodeRadius = 0f;                    // Nova: radius of destruction
        public float delayMin = 0f, delayMax = 0f;          // Echo: random delay before falling
        public bool directional = false;                    // Vector: only falls in faced direction
        public bool magnetic = false;                       // Polar: attracts metal tiles
        public bool phaseShift = false;                     // Ghost: passes through other Ghost tiles
        public bool splitsChain = false;                    // Fork: splits into two directions
        public Vector2Int? gatePair = null;                 // Gate: links two positions
        public float growTime = 0f;                         // Seed: time to grow vine
        public bool ridable = false;                        // Zero: Ember can ride during cascade

        [Header("Visual")]
        public GameObject prefab;                           // 3D model for rendering
        public AudioClip toppleSound;                       // SFX when toppled
        public ParticleSystem toppleParticles;              // VFX when toppled

        /// <summary>
        /// Gets a random delay for Echo tiles.
        /// </summary>
        public float GetDelay(System.Random rng)
        {
            if (delayMax <= 0f) return 0f;
            return (float)rng.NextDouble() * (delayMax - delayMin) + delayMin;
        }

        /// <summary>
        /// Gets the pull force for Polar tiles.
        /// </summary>
        public float GetPullForce(float distance) => magnetic ? 100f / (distance * distance + 1f) : 0f;
    }
}