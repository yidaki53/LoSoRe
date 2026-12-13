using UnityEngine;
using UnityEngine.InputSystem;
using System.Collections.Generic;
using CascadeZero.Gameplay.Grid;
using CascadeZero.Gameplay.Cascade;
using CascadeZero.ScriptableObjects;

namespace CascadeZero.Gameplay.Player
{
    /// <summary>
    /// Ember's movement and interaction controller.
    /// Handles walk, jump, climb, push/pull, sense, phase shift, and burst dash.
    /// Uses Unity New Input System (1.7.0+).
    /// </summary>
    public class EmberController : MonoBehaviour
    {
        [Header("Movement")]
        [SerializeField] private float moveSpeed = 5f;
        [SerializeField] private float jumpForce = 10f;
        [SerializeField] private float gravity = 20f;

        [Header("Interaction")]
        [SerializeField] private float pushForce = 3f;
        [SerializeField] private float senseRange = 3f;
        [SerializeField] private int phaseShiftUses = 3;

        [Header("References")]
        [SerializeField] private TileGrid tileGrid;
        [SerializeField] private CascadeSystem cascadeSystem;
        [SerializeField] private CascadeVisualizer cascadeVisualizer;

        [Header("Visual")]
        [SerializeField] private SpriteRenderer spriteRenderer;
        [SerializeField] private ParticleSystem senseParticles;
        [SerializeField] private ParticleSystem dashTrail;

        private Rigidbody2D rb;
        private Vector2Int currentGridPos;
        private bool isGrounded;
        private int remainingPhaseShifts;
        private float dashCooldown;
        private float senseCooldown;
        private bool isDashing;

        public Vector2Int CurrentGridPos => currentGridPos;
        public bool IsDashing => isDashing;

        private void Awake()
        {
            rb = GetComponent<Rigidbody2D>();
            if (rb == null)
            {
                rb = gameObject.AddComponent<Rigidbody2D>();
            }
            rb.bodyType = RigidbodyType2D.Kinematic;
            remainingPhaseShifts = phaseShiftUses;
            dashCooldown = 0f;
            senseCooldown = 0f;
        }

        private void Update()
        {
            // Cooldowns
            if (dashCooldown > 0) dashCooldown -= Time.deltaTime;
            if (senseCooldown > 0) senseCooldown -= Time.deltaTime;

            HandleMovement();
            HandleInteraction();
        }

        private void HandleMovement()
        {
            if (isDashing) return; // Can't control during dash

            float moveX = Input.GetAxisRaw("Horizontal");
            float moveY = Input.GetAxisRaw("Vertical");

            Vector2 velocity = new Vector2(moveX * moveSpeed, rb.linearVelocity.y);

            // Jump
            if (Input.GetButtonDown("Jump") && isGrounded)
            {
                velocity.y = jumpForce;
            }

            // Apply gravity
            velocity.y -= gravity * Time.deltaTime;

            rb.linearVelocity = velocity;

            // Update grid position (world coordinates: 1 unit = 1 tile)
            currentGridPos = new Vector2Int(
                Mathf.RoundToInt(transform.position.x),
                Mathf.RoundToInt(transform.position.y)
            );

            // Flip sprite based on direction
            if (spriteRenderer != null && moveX != 0)
            {
                spriteRenderer.flipX = moveX < 0;
            }
        }

        private void HandleInteraction()
        {
            // Push/Pull tile (hold X + direction)
            if (Input.GetKey(KeyCode.X))
            {
                float dirX = Input.GetAxisRaw("Horizontal");
                if (Mathf.Abs(dirX) > 0.1f)
                {
                    PushTile(dirX > 0 ? Direction.Right : Direction.Left);
                }
            }

            // Resonance Sense (Y/Triangle)
            if (Input.GetButtonDown("Sense") && senseCooldown <= 0)
            {
                PerformSense();
                senseCooldown = 10f;
            }

            // Phase Shift (B/Circle)
            if (Input.GetButtonDown("PhaseShift") && remainingPhaseShifts > 0)
            {
                PerformPhaseShift();
                remainingPhaseShifts--;
            }

            // Burst Dash (L2/R2 + direction)
            if (Input.GetButtonDown("BurstDash") && dashCooldown <= 0)
            {
                PerformBurstDash();
            }
        }

        private void PushTile(Direction direction)
        {
            var targetPos = currentGridPos + direction.ToVector2Int();
            var tile = tileGrid.GetTile(targetPos);

            if (tile != null && !tile.HasToppled)
            {
                // Start cascade simulation
                var gridState = tileGrid.GetSnapshot();
                var physicsLookup = new Dictionary<TileType, TilePhysics>();
                
                // Build physics lookup from grid
                for (int x = 0; x < tileGrid.Width; x++)
                {
                    for (int y = 0; y < tileGrid.Height; y++)
                    {
                        var t = tileGrid.GetTile(new Vector2Int(x, y));
                        if (t != null && t.physics != null)
                        {
                            physicsLookup[t.Type] = t.physics;
                        }
                    }
                }

                var events = cascadeSystem.SimulateCascade(
                    gridState, targetPos, direction, 42, physicsLookup
                );

                // Play the cascade visualization
                if (cascadeVisualizer != null)
                    cascadeVisualizer.PlayCascade(events);
                else
                    cascadeSystem.PlayCascade(events, OnCascadeEvent);
            }
        }

        private void OnCascadeEvent(CascadeEvent cascadeEvent)
        {
            Debug.Log($"Cascade event at {cascadeEvent.tilePosition}");
        }

        public void OnTileTopple(Vector2Int tilePos)
        {
            float distance = Vector2Int.Distance(currentGridPos, tilePos);
            if (distance <= 2) Debug.Log("Ember flinches!");
        }

        private void PerformSense()
        {
            if (senseParticles != null) senseParticles.Play();
            for (int dx = -Mathf.CeilToInt(senseRange); dx <= Mathf.CeilToInt(senseRange); dx++)
            {
                for (int dy = -Mathf.CeilToInt(senseRange); dy <= Mathf.CeilToInt(senseRange); dy++)
                {
                    var checkPos = currentGridPos + new Vector2Int(dx, dy);
                    var tile = tileGrid.GetTile(checkPos);
                    if (tile != null)
                        Debug.Log($"Tile at {checkPos}: {tile.Type}, Mass={tile.physics?.mass}, Delay={tile.DelayTimer}");
                }
            }
        }

        private void PerformPhaseShift()
        {
            float dirX = Input.GetAxisRaw("Horizontal");
            var targetPos = currentGridPos + (dirX > 0 ? Direction.Right : Direction.Left).ToVector2Int();
            var tile = tileGrid.GetTile(targetPos);
            if (tile != null) { tile.RotateCW(); Debug.Log($"Phase Shift: Rotated tile at {targetPos}"); }
        }

        private void PerformBurstDash()
        {
            float dirX = Input.GetAxisRaw("Horizontal");
            if (Mathf.Abs(dirX) < 0.1f) return;
            isDashing = true;
            dashCooldown = 5f;
            if (dashTrail != null) dashTrail.Play();
            rb.linearVelocity = new Vector2(dirX * moveSpeed * 3f, rb.linearVelocity.y);
            Invoke(nameof(EndDash), 0.2f);
        }

        private void EndDash() => isDashing = false;

        private void OnCollisionEnter2D(Collision2D collision)
        {
            if (collision.gameObject.CompareTag("Ground"))
                isGrounded = true;
        }

        private void OnCollisionExit2D(Collision2D collision)
        {
            if (collision.gameObject.CompareTag("Ground"))
                isGrounded = false;
        }
    }
}