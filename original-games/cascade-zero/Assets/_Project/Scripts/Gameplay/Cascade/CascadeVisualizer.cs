using UnityEngine;
using System.Collections.Generic;
using CascadeZero.Gameplay.Grid;
using CascadeZero.Gameplay.Cascade;

namespace CascadeZero.Gameplay.Cascade
{
    /// <summary>
    /// Visualizes the pre-computed cascade timeline.
    /// Plays events at configurable speed with Ember's reactions.
    /// </summary>
    public class CascadeVisualizer : MonoBehaviour
    {
        [Header("References")]
        [SerializeField] private TileGrid tileGrid;
        [SerializeField] private EmberController emberController;
        [SerializeField] private CoreActivator coreActivator;

        [Header("Visualization")]
        [SerializeField] private float playSpeed = 1f;
        [SerializeField] private Color toppleColor = Color.gray;
        [SerializeField] private ParticleSystem toppleParticles;

        [Header("Camera")]
        [SerializeField] private Camera mainCamera;
        [SerializeField] private float cameraFollowSpeed = 5f;
        [SerializeField] private Vector2 cameraBounds = new Vector2(10f, 7.5f);

        private List<CascadeEvent> currentEvents;
        private int currentEventIndex;
        private float eventTimer;
        private bool isPlaying;
        private Vector2 cameraTarget;

        public bool IsPlaying => isPlaying;

        public void PlayCascade(List<CascadeEvent> events)
        {
            currentEvents = events;
            currentEventIndex = 0;
            eventTimer = 0f;
            isPlaying = true;
            cameraTarget = mainCamera.transform.position.xy;

            if (events.Count > 0)
            {
                ExecuteEvent(events[0]);
            }

            Debug.Log($"Playing cascade with {events.Count} events");
        }

        private void Update()
        {
            if (!isPlaying || currentEvents == null) return;

            eventTimer += Time.deltaTime * playSpeed;

            if (currentEventIndex < currentEvents.Count - 1)
            {
                var nextEvent = currentEvents[currentEventIndex + 1];
                if (eventTimer >= nextEvent.delay)
                {
                    currentEventIndex++;
                    eventTimer = 0f;
                    ExecuteEvent(currentEvents[currentEventIndex]);
                }
            }
            else
            {
                // Cascade complete
                isPlaying = false;
                OnCascadeComplete();
            }

            // Update camera
            UpdateCamera();
        }

        private void ExecuteEvent(CascadeEvent cascadeEvent)
        {
            var tile = tileGrid.GetTile(cascadeEvent.tilePosition);
            if (tile != null && !tile.HasToppled)
            {
                // Visual feedback
                tile.StartTopple(cascadeEvent.fallDirection, new System.Random(42));

                // Play particles
                if (toppleParticles != null)
                {
                    var pos = new Vector3(cascadeEvent.tilePosition.x * 32f, cascadeEvent.tilePosition.y * 32f, 0);
                    Instantiate(toppleParticles, pos, Quaternion.identity);
                }

                // Ember reaction
                emberController.OnTileTopple(cascadeEvent.tilePosition);

                // Update camera target
                cameraTarget = new Vector2(cascadeEvent.tilePosition.x * 32f, cascadeEvent.tilePosition.y * 32f);

                Debug.Log($"Event: {cascadeEvent.tilePosition} -> {cascadeEvent.fallDirection}");
            }
        }

        private void UpdateCamera()
        {
            if (mainCamera == null) return;

            // Smooth follow
            Vector2 currentPos = mainCamera.transform.position.xy;
            Vector2 newPos = Vector2.Lerp(currentPos, cameraTarget, cameraFollowSpeed * Time.deltaTime);

            // Clamp to bounds
            newPos.x = Mathf.Clamp(newPos.x, -cameraBounds.x, cameraBounds.x);
            newPos.y = Mathf.Clamp(newPos.y, -cameraBounds.y, cameraBounds.y);

            mainCamera.transform.position = new Vector3(newPos.x, newPos.y, mainCamera.transform.position.z);
        }

        private void OnCascadeComplete()
        {
            // Check if core was reached
            if (coreActivator != null && !coreActivator.IsActive)
            {
                // Check if cascade reached core position
                var corePos = coreActivator.transform.position;
                var coreGridPos = new Vector2Int(
                    Mathf.RoundToInt(corePos.x / 32f),
                    Mathf.RoundToInt(corePos.y / 32f)
                );

                // If cascade reached core, activate it
                if (tileGrid.CanReachExit())
                {
                    coreActivator.Activate();
                }
            }

            Debug.Log("Cascade visualization complete");
        }
    }
}