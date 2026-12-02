using UnityEngine;

namespace CascadeZero.Gameplay.Grid
{
    /// <summary>
    /// All 13 original tile types from the GDD.
    /// Each has unique physics behavior: mass, friction, magnetism, phase shift, gating, growth.
    /// </summary>
    public enum TileType
    {
        None = 0,
        Prime = 1,      // Standard topple, triggers neighbors
        Anchor = 2,     // Heavy base, crushes tiles below, falls 0.5x speed
        Nova = 3,       // Radius-2 destruction on topple
        Spring = 4,     // Launches Ember/tiles upward (15 m/s)
        Bridge = 5,     // Becomes solid platform after topple
        Echo = 6,       // Falls after N seconds (1-5s)
        Vector = 7,     // Only falls in faced direction
        Polar = 8,      // Attracts metal tiles (range 3, force=k/d^2)
        Ghost = 9,      // Passes through other Ghost tiles
        Fork = 10,      // Splits cascade into two perpendicular directions
        Gate = 11,      // Links two positions (A<->B), momentum preserved
        Seed = 12,      // Grows climbable vine over 3s
        Zero = 13       // Unique: Ember can ride it during cascade
    }

    /// <summary>
    /// Direction for tile toppling and player pushing.
    /// </summary>
    public enum Direction
    {
        Up = 0,
        Right = 1,
        Down = 2,
        Left = 3
    }

    public static class DirectionExtensions
    {
        public static Vector2Int ToVector2Int(this Direction dir)
        {
            return dir switch
            {
                Direction.Up => Vector2Int.up,
                Direction.Right => Vector2Int.right,
                Direction.Down => Vector2Int.down,
                Direction.Left => Vector2Int.left,
                _ => Vector2Int.zero
            };
        }

        public static Direction Opposite(this Direction dir)
        {
            return (Direction)(((int)dir + 2) % 4);
        }

        public static Direction RotateCW(this Direction dir)
        {
            return (Direction)(((int)dir + 1) % 4);
        }

        public static Direction RotateCCW(this Direction dir)
        {
            return (Direction)(((int)dir + 3) % 4);
        }
    }
}