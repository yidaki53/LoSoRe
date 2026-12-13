using System.Collections.Generic;
using UnityEngine;
using CascadeZero.Gameplay.Grid;
using CascadeZero.ScriptableObjects;

namespace CascadeZero.Gameplay.Cascade
{
    /// <summary>
    /// Deterministic cascade simulation system.
    /// No Unity Physics - pure grid-based event timeline.
    /// Same seed = identical cascade every time.
    /// </summary>
    public class CascadeSystem : MonoBehaviour
    {
        [Header("Simulation Settings")]
        [SerializeField] private uint seed = 42;
        [SerializeField] private float simulationSpeed = 1f;

        private List<CascadeEvent> eventTimeline;
        private int currentEventIndex;
        private float eventTimer;
        private bool isSimulating;

        public bool IsSimulating => isSimulating;
        public List<CascadeEvent> EventTimeline => eventTimeline;

        /// <summary>
        /// Pre-compute the entire cascade timeline from a push.
        /// Returns a deterministic list of events.
        /// </summary>
        public List<CascadeEvent> SimulateCascade(
            GridState grid,
            Vector2Int pushPosition,
            Direction pushDirection,
            uint simSeed,
            Dictionary<TileType, TilePhysics> physicsLookup)
        {
            var events = new List<CascadeEvent>();
            var visited = new HashSet<Vector2Int>();
            var queue = new Queue<CascadeEvent>();

            // Initial push event
            var initialEvent = new CascadeEvent(
                pushPosition,
                pushDirection,
                0f,
                grid.GetTile(pushPosition).type,
                new List<Vector2Int>()
            );
            queue.Enqueue(initialEvent);
            visited.Add(pushPosition);

            while (queue.Count > 0)
            {
                var current = queue.Dequeue();
                events.Add(current);
                var neighbors = GetAffectedTiles(grid, current.tilePosition, current.fallDirection, physicsLookup);

                foreach (var neighbor in neighbors)
                {
                    if (!visited.Contains(neighbor))
                    {
                        visited.Add(neighbor);
                        var neighborTile = grid.GetTile(neighbor);
                        var delay = GetDelay(neighborTile.type, physicsLookup, simSeed);
                        var neighborEvent = new CascadeEvent(neighbor, current.fallDirection, delay, neighborTile.type, new List<Vector2Int> { neighbor });
                        queue.Enqueue(neighborEvent);
                    }
                }
            }

            events.Sort((a, b) => a.delay.CompareTo(b.delay));
            return events;
        }

        private List<Vector2Int> GetAffectedTiles(GridState grid, Vector2Int pos, Direction dir, Dictionary<TileType, TilePhysics> physicsLookup)
        {
            var affected = new List<Vector2Int>();
            var tile = grid.GetTile(pos);
            var fallPos = pos + dir.ToVector2Int();
            if (grid.HasTile(fallPos)) affected.Add(fallPos);

            if (tile.type == TileType.Nova)
            {
                for (int dx = -2; dx <= 2; dx++)
                    for (int dy = -2; dy <= 2; dy++)
                    {
                        var checkPos = pos + new Vector2Int(dx, dy);
                        if (grid.HasTile(checkPos) && checkPos != pos) affected.Add(checkPos);
                    }
            }

            if (tile.type == TileType.Fork)
            {
                foreach (var perpDir in new[] { Direction.Up, Direction.Down, Direction.Left, Direction.Right })
                {
                    if (perpDir != dir && perpDir != dir.Opposite())
                    {
                        var perpPos = pos + perpDir.ToVector2Int();
                        if (grid.HasTile(perpPos)) affected.Add(perpPos);
                    }
                }
            }
            return affected;
        }

        private float GetDelay(TileType type, Dictionary<TileType, TilePhysics> physicsLookup, uint seed)
        {
            if (type == TileType.Echo)
            {
                TilePhysics physics = null;
                physicsLookup.TryGetValue(type, out physics);
                if (physics != null) return physics.GetDelay(new System.Random((int)seed));
            }
            return 0f;
        }

        public void PlayCascade(List<CascadeEvent> events, System.Action<CascadeEvent> onEvent)
        {
            eventTimeline = events;
            currentEventIndex = 0;
            eventTimer = 0f;
            isSimulating = true;
            if (events.Count > 0 && onEvent != null) onEvent(events[0]);
        }

        private void Update()
        {
            if (!isSimulating || eventTimeline == null || eventTimeline.Count == 0) return;
            eventTimer += Time.deltaTime * simulationSpeed;
            if (currentEventIndex < eventTimeline.Count - 1)
            {
                var nextEvent = eventTimeline[currentEventIndex + 1];
                if (eventTimer >= nextEvent.delay) { currentEventIndex++; eventTimer = 0f; }
            }
            else { isSimulating = false; }
        }
    }
}