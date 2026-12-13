using System.Collections.Generic;
using UnityEngine;
using CascadeZero.Gameplay.Grid;
using CascadeZero.Core;
using CascadeZero.ScriptableObjects;
using CascadeZero.Gameplay.Cascade;

namespace CascadeZero.Gameplay.Grid
{
    public class TileGrid : MonoBehaviour
    {
        [Header("Grid Settings")]
        public int width = 20;
        public int height = 15;
        public float tileSize = 32f;

        [Header("References")]
        public Transform tilesParent;
        public TilePhysics[] tilePhysicsLibrary;

        private Tile[,] grid;
        private Dictionary<TileType, TilePhysics> physicsLookup;
        private Vector2Int playerPosition;
        private Vector2Int exitPosition;
        private Vector2Int startTilePos;
        private Vector2Int endTilePos;

        public int Width => width;
        public int Height => height;
        public Vector2Int PlayerPosition => playerPosition;
        public Vector2Int ExitPosition => exitPosition;
        public Vector2Int StartTilePosition => startTilePos;
        public Vector2Int EndTilePosition => endTilePos;

        private void Awake()
        {
            grid = new Tile[width, height];
            BuildPhysicsLookup();
        }

        private void BuildPhysicsLookup()
        {
            physicsLookup = new Dictionary<TileType, TilePhysics>();
            if (tilePhysicsLibrary != null)
            {
                foreach (var tp in tilePhysicsLibrary)
                {
                    if (tp != null && tp.type != TileType.None)
                    {
                        physicsLookup[tp.type] = tp;
                    }
                }
            }
        }

        public TilePhysics GetPhysics(TileType type)
        {
            physicsLookup.TryGetValue(type, out var physics);
            return physics;
        }

        public bool InBounds(Vector2Int pos)
        {
            return pos.x >= 0 && pos.x < width && pos.y >= 0 && pos.y < height;
        }

        public Tile GetTile(Vector2Int pos)
        {
            if (!InBounds(pos)) return null;
            return grid[pos.x, pos.y];
        }

        public void SetTile(Vector2Int pos, Tile tile)
        {
            if (!InBounds(pos)) return;
            grid[pos.x, pos.y] = tile;
            if (tile != null) tile.Initialize(pos);
        }

        public void RemoveTile(Vector2Int pos)
        {
            if (!InBounds(pos)) return;
            var tile = grid[pos.x, pos.y];
            if (tile != null) Destroy(tile.gameObject);
            grid[pos.x, pos.y] = null;
        }

        public void SetPlayerPosition(Vector2Int pos) => playerPosition = pos;
        public void SetExitPosition(Vector2Int pos) => exitPosition = pos;
        public void SetStartTile(Vector2Int pos) => startTilePos = pos;
        public void SetEndTile(Vector2Int pos) => endTilePos = pos;

        /// <summary>
        /// Serialize grid to level data for saving.
        /// </summary>
        public LevelData Serialize()
        {
            var data = new LevelData
            {
                gridWidth = width,
                gridHeight = height,
                playerStart = playerPosition,
                exitPosition = exitPosition,
                startTile = startTilePos,
                endTile = endTilePos,
                tiles = new List<TileData>()
            };

            for (int x = 0; x < width; x++)
            {
                for (int y = 0; y < height; y++)
                {
                    var tile = grid[x, y];
                    if (tile != null)
                    {
                        data.tiles.Add(new TileData
                        {
                            x = x,
                            y = y,
                            z = tile.ZDepth,  // Z-depth for 2.5D
                            type = tile.Type,
                            rotation = tile.FacingDirection,
                            isPermanent = tile.IsPermanent
                        });
                    }
                }
            }

            return data;
        }

        /// <summary>
        /// Deserialize level data into grid.
        /// </summary>
        public void Deserialize(LevelData data)
        {
            width = data.gridWidth;
            height = data.gridHeight;
            grid = new Tile[width, height];
            
            playerPosition = data.playerStart;
            exitPosition = data.exitPosition;
            startTilePos = data.startTile;
            endTilePos = data.endTile;

            foreach (var tileData in data.tiles)
            {
                var physics = GetPhysics(tileData.type);
                if (physics == null) continue;

                var tileObj = Instantiate(physics.prefab, tilesParent);
                var tile = tileObj.GetComponent<Tile>();
                tile.SetPhysics(physics);
                SetTile(new Vector2Int(tileData.x, tileData.y), tile);
                tile.Initialize(tile.GridPosition, tileData.rotation, tileData.isPermanent);
                
                tile.UpdateTransform();
            }
        }

        /// <summary>
        /// Check if exit is reachable from player position (pathfinding).
        /// </summary>
        public bool CanReachExit()
        {
            var visited = new bool[width, height];
            var queue = new Queue<Vector2Int>();
            queue.Enqueue(playerPosition);
            visited[playerPosition.x, playerPosition.y] = true;

            while (queue.Count > 0)
            {
                var current = queue.Dequeue();
                if (current == exitPosition) return true;

                foreach (Direction dir in System.Enum.GetValues(typeof(Direction)))
                {
                    var next = current + dir.ToVector2Int();
                    if (InBounds(next) && !visited[next.x, next.y])
                    {
                        var tile = GetTile(next);
                        if (tile == null || tile.Type == TileType.Bridge || next == exitPosition)
                        {
                            visited[next.x, next.y] = true;
                            queue.Enqueue(next);
                        }
                    }
                }
            }
            return false;
        }

        /// <summary>
        /// Check if all non-permanent tiles have toppled.
        /// </summary>
        public bool AllToppled()
        {
            for (int x = 0; x < width; x++)
            {
                for (int y = 0; y < height; y++)
                {
                    var tile = grid[x, y];
                    if (tile != null && !tile.IsPermanent && !tile.HasToppled)
                        return false;
                }
            }
            return true;
        }

        /// <summary>
        /// Create a snapshot of the current grid state for deterministic simulation.
        /// </summary>
        public GridState GetSnapshot()
        {
            var state = new GridState
            {
                width = width,
                height = height,
                tiles = new CascadeZero.Gameplay.Cascade.TileData[width, height],
                playerPosition = playerPosition,
                exitPosition = exitPosition,
                startTile = startTilePos,
                endTile = endTilePos
            };

            for (int x = 0; x < width; x++)
            {
                for (int y = 0; y < height; y++)
                {
                    var tile = grid[x, y];
                    if (tile != null)
                    {
                        state.tiles[x, y] = new CascadeZero.Gameplay.Cascade.TileData
                        {
                            type = tile.Type,
                            rotation = tile.FacingDirection,
                            isPermanent = tile.IsPermanent,
                            hasToppled = tile.HasToppled,
                            delayTimer = tile.DelayTimer
                        };
                    }
                }
            }

            return state;
        }
    }

    [System.Serializable]
    public class LevelData
    {
        public int gridWidth;
        public int gridHeight;
        public Vector2Int playerStart;
        public Vector2Int exitPosition;
        public Vector2Int startTile;
        public Vector2Int endTile;
        public List<TileData> tiles = new List<TileData>();
        public List<Vector2Int> bambooShoots = new List<Vector2Int>();
        public List<TutorialStepJson> tutorialSteps = new List<TutorialStepJson>();
        public float parTime = 30f;
        public int parMoves = 3;
    }

    [System.Serializable]
    public class TileData
    {
        public int x;
        public int y;
        public int z;  // Z-depth for 2.5D
        public TileType type;
        public Direction rotation;
        public bool isPermanent;
        public bool hasToppled;
        public float delayTimer;
    }
}