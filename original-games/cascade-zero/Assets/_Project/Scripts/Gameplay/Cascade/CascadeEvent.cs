using System.Collections.Generic;
using UnityEngine;
using CascadeZero.Gameplay.Grid;

namespace CascadeZero.Gameplay.Cascade
{
    /// <summary>
    /// Represents a single event in the cascade timeline.
    /// Immutable for deterministic replay.
    /// </summary>
    public struct CascadeEvent
    {
        public Vector2Int tilePosition;
        public Direction fallDirection;
        public float delay;
        public TileType triggerType;
        public List<Vector2Int> affectedTiles;

        public CascadeEvent(Vector2Int pos, Direction dir, float delay, TileType type, List<Vector2Int> affected)
        {
            tilePosition = pos;
            fallDirection = dir;
            this.delay = delay;
            triggerType = type;
            affectedTiles = affected;
        }
    }
}