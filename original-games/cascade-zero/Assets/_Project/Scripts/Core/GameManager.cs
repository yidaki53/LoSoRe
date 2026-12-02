using UnityEngine;
using System.Collections.Generic;
using System.IO;
using CascadeZero.Gameplay.Grid;
using CascadeZero.Gameplay.Cascade;

namespace CascadeZero.Core
{
    /// <summary>
    /// Main game manager for Cascade Zero.
    /// Handles scene loading, chamber management, and game state.
    /// Uses JSON parsing for chamber data (no Unity-specific serialization).
    /// </summary>
    public class GameManager : MonoBehaviour
    {
        [Header("References")]
        [SerializeField] private TileGrid tileGrid;
        [SerializeField] private CascadeSystem cascadeSystem;
        [SerializeField] private EmberController emberController;
        [SerializeField] private CoreActivator coreActivator;
        [SerializeField] private MemoryFragmentPlayer memoryPlayer;
        [SerializeField] private CascadeVisualizer cascadeVisualizer;

        [Header("Current Chamber")]
        [SerializeField] private string currentChamberId = "sector0_00";
        [SerializeField] private bool chamberComplete = false;

        public static GameManager Instance { get; private set; }
        public bool ChamberComplete => chamberComplete;

        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
                DontDestroyOnLoad(gameObject);
            }
            else
            {
                Destroy(gameObject);
                return;
            }
        }

        private void Start()
        {
            LoadChamber(currentChamberId);
        }

        public void LoadChamber(string chamberId)
        {
            currentChamberId = chamberId;
            chamberComplete = false;

            var chamberPath = Path.Combine(Application.streamingAssetsPath, "Chambers", $"{chamberId}.json");
            var chamberData = LoadChamberData(chamberPath);

            if (chamberData != null)
            {
                tileGrid.Deserialize(chamberData);

                if (emberController != null)
                {
                    emberController.transform.position = new Vector3(
                        chamberData.playerStart.x * 32f,
                        chamberData.playerStart.y * 32f, 0);
                }

                if (coreActivator != null)
                    coreActivator.SetPosition(chamberData.exitPosition);

                Debug.Log($"Loaded chamber: {chamberId}");
            }
            else Debug.LogError($"Failed to load chamber: {chamberId}");
        }

        public void OnCascadeComplete()
        {
            // Check if core was reached
            if (tileGrid.CanReachExit() && tileGrid.AllToppled())
            {
                CompleteChamber();
            }
        }

        private void CompleteChamber()
        {
            chamberComplete = true;
            if (coreActivator != null) coreActivator.Activate();

            var fragmentPath = Path.Combine(Application.streamingAssetsPath, "MemoryFragments",
                $"fragment_{currentChamberId}_awakening.json");
            if (memoryPlayer != null) memoryPlayer.PlayFragment(fragmentPath);

            SaveManager.Instance?.SaveChamberComplete(currentChamberId);
            Debug.Log("Chamber complete! Core activated.");
        }

        private LevelData LoadChamberData(string path)
        {
            if (!File.Exists(path)) { Debug.LogError($"Chamber file not found: {path}"); return null; }
            try
            {
                var json = File.ReadAllText(path);
                var chamberJson = JsonUtility.FromJson<ChamberJson>(json);
                var data = new LevelData
                {
                    gridWidth = chamberJson.gridWidth,
                    gridHeight = chamberJson.gridHeight,
                    playerStart = new Vector2Int(chamberJson.emberStart.x, chamberJson.emberStart.y),
                    exitPosition = new Vector2Int(chamberJson.corePosition.x, chamberJson.corePosition.y),
                    startTile = new Vector2Int(chamberJson.startTile.x, chamberJson.startTile.y),
                    endTile = new Vector2Int(chamberJson.endTile.x, chamberJson.endTile.y),
                    parTime = chamberJson.parTime,
                    parMoves = chamberJson.parMoves,
                    tiles = new List<TileData>()
                };

                foreach (var tileJson in chamberJson.tiles)
                {
                    data.tiles.Add(new TileData
                    {
                        x = tileJson.x, y = tileJson.y,
                        type = ParseTileType(tileJson.type),
                        rotation = (Direction)tileJson.rotation,
                        isPermanent = false
                    });
                }
                return data;
            }
            catch (Exception e) { Debug.LogError($"Error parsing chamber JSON: {e.Message}"); return null; }
        }

        private TileType ParseTileType(string type) => type.ToLower() switch
        {
            "prime" => TileType.Prime, "anchor" => TileType.Anchor, "nova" => TileType.Nova,
            "spring" => TileType.Spring, "bridge" => TileType.Bridge, "echo" => TileType.Echo,
            "vector" => TileType.Vector, "polar" => TileType.Polar, "ghost" => TileType.Ghost,
            "fork" => TileType.Fork, "gate" => TileType.Gate, "seed" => TileType.Seed,
            "zero" => TileType.Zero, _ => TileType.None
        };
    }

    [System.Serializable] public class ChamberJson
    {
        public string chamberId, sector, memoryFragment;
        public int gridWidth, gridHeight, parMoves;
        public float parTime, nullLevel;
        public TileJson[] tiles;
        public Vec2Json emberStart, corePosition, startTile, endTile;
    }
    [System.Serializable] public class TileJson { public int x, y, rotation; public string type; }
    [System.Serializable] public class Vec2Json { public int x, y; }
}