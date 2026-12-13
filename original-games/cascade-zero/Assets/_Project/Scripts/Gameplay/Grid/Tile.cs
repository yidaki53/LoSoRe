using UnityEngine;
using CascadeZero.Gameplay.Grid;
using CascadeZero.ScriptableObjects;

namespace CascadeZero.Gameplay.Grid
{
    /// <summary>
    /// Runtime tile instance on the grid.
    /// </summary>
    public class Tile : MonoBehaviour
    {
        [Header("Configuration")]
        public TilePhysics physics;

        [Header("Runtime State")]
        public TileType Type => physics ? physics.type : TileType.None;
        public Vector2Int GridPosition { get; private set; }
        public Direction FacingDirection { get; private set; } = Direction.Up;
        public bool HasToppled { get; private set; } = false;
        public bool IsPermanent { get; private set; } = false;
        public float DelayTimer { get; private set; } = 0f;
        public int ZDepth { get; private set; } = 0;  // 0=surface, 1=deeper, 2=core

        // For magnetic tiles (Polar)
        public bool IsMetal => Type == TileType.Anchor || Type == TileType.Polar;

        // For phase tiles (Ghost)
        public bool IsPhased => Type == TileType.Ghost;

        // For delay tiles (Echo)
        public bool IsDelaying => DelayTimer > 0f;

        private SpriteRenderer spriteRenderer;
        private ParticleSystem particles;

        private void Awake()
        {
            spriteRenderer = GetComponent<SpriteRenderer>();
            particles = GetComponentInChildren<ParticleSystem>();
        }

        public void Initialize(Vector2Int gridPos, Direction facing = Direction.Up, bool permanent = false)
        {
            GridPosition = gridPos;
            FacingDirection = facing;
            IsPermanent = permanent;
            HasToppled = false;
            DelayTimer = 0f;
            UpdateTransform();
        }

        public void SetPhysics(TilePhysics newPhysics)
        {
            physics = newPhysics;
            if (spriteRenderer && physics?.prefab != null)
            {
                var prefabSprite = physics.prefab.GetComponent<SpriteRenderer>();
                if (prefabSprite) spriteRenderer.sprite = prefabSprite.sprite;
            }
        }

        public void UpdateTransform()
        {
            // 2.5D: use ZDepth for layering
            int z = ZDepth;
            // World coordinates: 1 unit = 1 tile (no pixel scaling)
            transform.position = new Vector3(GridPosition.x, GridPosition.y, z);
            
            // Rotate sprite for directional tiles (Vector)
            if (physics?.directional == true)
            {
                float angle = FacingDirection switch
                {
                    Direction.Up => 0,
                    Direction.Right => -90,
                    Direction.Down => 180,
                    Direction.Left => 90,
                    _ => 0
                };
                transform.rotation = Quaternion.Euler(0, 0, angle);
            }
        }

        public void RotateCW()
        {
            FacingDirection = FacingDirection.RotateCW();
            UpdateTransform();
        }

        public void StartTopple(Direction pushDirection, System.Random rng)
        {
            if (HasToppled || IsPermanent) return;
            
            HasToppled = true;
            
            // Handle delay (Echo tiles)
            if (physics != null && physics.delayMax > 0)
            {
                DelayTimer = physics.GetDelay(rng);
                return; // Will topple after delay
            }

            ExecuteTopple(pushDirection);
        }

        public void UpdateDelay(float dt)
        {
            if (DelayTimer > 0)
            {
                DelayTimer -= dt;
                if (DelayTimer <= 0)
                {
                    ExecuteTopple(FacingDirection);
                }
            }
        }

        private void ExecuteTopple(Direction pushDirection)
        {
            // Play particles
            if (physics?.toppleParticles != null)
            {
                Instantiate(physics.toppleParticles, transform.position, Quaternion.identity);
            }

            // Play sound
            if (physics?.toppleSound != null)
            {
                AudioSource.PlayClipAtPoint(physics.toppleSound, transform.position);
            }

            // Visual feedback
            if (spriteRenderer != null)
            {
                spriteRenderer.color = Color.gray;
            }

            // Disable collider
            var col = GetComponent<Collider2D>();
            if (col != null) col.enabled = false;
        }

        public void OnCrushed()
        {
            // Anchor tiles crush others
            if (physics?.crushesBelow == true) return; // Anchor tiles don't get crushed
            
            Destroy(gameObject);
        }

        public void OnPlayerInteract()
        {
            // Override in derived classes or via physics
        }

        private void OnDrawGizmosSelected()
        {
            if (physics?.magnetic == true)
            {
                Gizmos.color = Color.cyan;
                Gizmos.DrawWireSphere(transform.position, 3f * 32f);
            }
        }
    }
}