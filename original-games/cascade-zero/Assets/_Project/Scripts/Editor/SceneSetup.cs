using UnityEngine;
using UnityEngine.SceneManagement;
using System.Collections.Generic;
using CascadeZero.Gameplay.Grid;
using CascadeZero.Gameplay.Cascade;
using CascadeZero.Gameplay.Player;
using CascadeZero.Gameplay.Narrative;
using CascadeZero.Core;

namespace CascadeZero.Editor
{
    /// <summary>
    /// Programmatic scene setup for Cascade Zero.
    /// Creates the entire Antechamber scene via code - no manual Unity Editor wiring needed.
    /// 
    /// Based on research from:
    /// - Unity AI Bridge (butterlatte-zhang) - 62 tools for remote-controlling Unity Editor
    /// - Unity AI Skills (Xenoneqq) - Prefab-first workflow via editor CLI
    /// - Unity 6 SceneManager.CreateScene() for runtime scene creation
    /// 
    /// Usage: Add this script to an empty scene, press Play. It will build everything.
    /// </summary>
    public class SceneSetup : MonoBehaviour
    {
        [Header("Scene Configuration")]
        [SerializeField] private string sceneName = "Antechamber";
        [SerializeField] private string chamberId = "sector0_00";
        [SerializeField] private Vector2Int gridSize = new Vector2Int(20, 15);
        [SerializeField] private float tileSize = 32f;

        // Created references
        private GameManager gameManager;
        private TileGrid tileGrid;
        private EmberController emberController;
        private CascadeSystem cascadeSystem;
        private CascadeVisualizer cascadeVisualizer;
        private CoreActivator coreActivator;
        private MemoryFragmentPlayer memoryPlayer;
        private SaveManager saveManager;
        private NullManager nullManager;
        private Camera mainCamera;
        private Light mainLight;

        private void Start() => SetupScene();

        public void SetupScene()
        {
            Debug.Log($"=== Setting up scene: {sceneName} ===");
            CreateGameManager();
            CreateSaveManager();
            CreateNullManager();
            CreateCamera();
            CreateLighting();
            CreateTileGrid();
            CreateCascadeSystem();
            CreateCascadeVisualizer();
            CreateCoreActivator();
            CreateMemoryFragmentPlayer();
            CreateEmber();
            WireReferences();
            if (gameManager != null) gameManager.LoadChamber(chamberId);
            Debug.Log("=== Scene setup complete! ===");
        }

        private void CreateGameManager()
        {
            var go = new GameObject("GameManager");
            gameManager = go.AddComponent<GameManager>();
            Object.DontDestroyOnLoad(go);
        }

        private void CreateSaveManager()
        {
            var go = new GameObject("SaveManager");
            saveManager = go.AddComponent<SaveManager>();
            Object.DontDestroyOnLoad(go);
        }

        private void CreateNullManager()
        {
            var go = new GameObject("NullManager");
            nullManager = go.AddComponent<NullManager>();
            Object.DontDestroyOnLoad(go);
        }

        private void CreateCamera()
        {
            var go = new GameObject("MainCamera");
            go.tag = "MainCamera";
            mainCamera = go.AddComponent<Camera>();
            mainCamera.orthographic = true;
            mainCamera.orthographicSize = 10f;
            mainCamera.backgroundColor = new Color(0.1f, 0.15f, 0.1f);
            mainCamera.transform.position = new Vector3(320f, 240f, -10f);
        }

        private void CreateLighting()
        {
            var go = new GameObject("DirectionalLight");
            mainLight = go.AddComponent<Light>();
            mainLight.type = LightType.Directional;
            mainLight.color = new Color(1f, 0.9f, 0.7f);
            mainLight.transform.rotation = Quaternion.Euler(180f, 0f, 0f);
        }

        private void CreateTileGrid()
        {
            var go = new GameObject("TileGrid");
            tileGrid = go.AddComponent<TileGrid>();
            tileGrid.width = gridSize.x;
            tileGrid.height = gridSize.y;
            tileGrid.tileSize = tileSize;
            var tilesParent = new GameObject("Tiles");
            tilesParent.transform.SetParent(go.transform);
            tileGrid.tilesParent = tilesParent.transform;
        }

        private void CreateCascadeSystem()
        {
            var go = new GameObject("CascadeSystem");
            cascadeSystem = go.AddComponent<CascadeSystem>();
            cascadeSystem.seed = 42;
        }

        private void CreateCascadeVisualizer()
        {
            var go = new GameObject("CascadeVisualizer");
            cascadeVisualizer = go.AddComponent<CascadeVisualizer>();
            cascadeVisualizer.playSpeed = 1f;
            cascadeVisualizer.cameraFollowSpeed = 5f;
        }

        private void CreateCoreActivator()
        {
            var go = new GameObject("CoreActivator");
            coreActivator = go.AddComponent<CoreActivator>();
            coreActivator.inactiveColor = Color.gray;
            coreActivator.activeColor = Color.cyan;
        }

        private void CreateMemoryFragmentPlayer()
        {
            var go = new GameObject("MemoryFragmentPlayer");
            memoryPlayer = go.AddComponent<MemoryFragmentPlayer>();
            memoryPlayer.textSpeed = 50f;
        }

        private void CreateEmber()
        {
            var go = new GameObject("Ember");
            go.AddComponent<Rigidbody2D>().bodyType = RigidbodyType2D.Kinematic;
            var col = go.AddComponent<BoxCollider2D>();
            col.size = new Vector2(0.8f, 1.2f);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sortingOrder = 10;
            emberController = go.AddComponent<EmberController>();
            emberController.moveSpeed = 5f;
            emberController.jumpForce = 10f;
            emberController.phaseShiftUses = 3;
            go.transform.position = new Vector3(64f, 384f, 0);
        }

        private void WireReferences()
        {
            SetField(gameManager, typeof(GameManager), "tileGrid", tileGrid);
            SetField(gameManager, typeof(GameManager), "cascadeSystem", cascadeSystem);
            SetField(gameManager, typeof(GameManager), "emberController", emberController);
            SetField(gameManager, typeof(GameManager), "coreActivator", coreActivator);
            SetField(gameManager, typeof(GameManager), "memoryPlayer", memoryPlayer);
            SetField(gameManager, typeof(GameManager), "cascadeVisualizer", cascadeVisualizer);
            SetField(emberController, typeof(EmberController), "tileGrid", tileGrid);
            SetField(emberController, typeof(EmberController), "cascadeSystem", cascadeSystem);
            SetField(emberController, typeof(EmberController), "cascadeVisualizer", cascadeVisualizer);
            SetField(emberController, typeof(EmberController), "spriteRenderer", emberController.GetComponent<SpriteRenderer>());
            SetField(cascadeVisualizer, typeof(CascadeVisualizer), "tileGrid", tileGrid);
            SetField(cascadeVisualizer, typeof(CascadeVisualizer), "emberController", emberController);
            SetField(cascadeVisualizer, typeof(CascadeVisualizer), "coreActivator", coreActivator);
            SetField(cascadeVisualizer, typeof(CascadeVisualizer), "mainCamera", mainCamera);
            SetField(nullManager, typeof(NullManager), "mainCamera", mainCamera);
            Debug.Log("All references wired!");
        }

        private void SetField(object target, System.Type type, string fieldName, object value)
        {
            var field = type.GetField(fieldName, System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
            if (field != null) { field.SetValue(target, value); Debug.Log($"  Wired {target.name}.{fieldName}"); }
            else { Debug.LogWarning($"  Field '{fieldName}' not found on {type.Name}"); }
        }

        public static void SteamBuild()
        {
            var buildPath = "Build/Steam/CascadeZero.exe";
            var options = new BuildPlayerOptions
            {
                scenes = GetEnabledScenes(),
                locationPathName = buildPath,
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None
            };

            // Set Steam App ID
            PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Standalone, "com.losore.cascadezero");
            PlayerSettings.productName = "Cascade Zero";
            PlayerSettings.companyName = "LoSoRe";

            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            {
                throw new System.Exception($"Steam build failed: {report.summary.result}");
            }
            Debug.Log($"Steam build successful: {buildPath}");
        }

        public static void PS5Build()
        {
            var buildPath = "Build/PS5";
            var options = new BuildPlayerOptions
            {
                scenes = GetEnabledScenes(),
                locationPathName = buildPath,
                target = BuildTarget.PS5,
                options = BuildOptions.None
            };

            PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.PS5, "com.losore.cascadezero");
            PlayerSettings.productName = "Cascade Zero";
            PlayerSettings.companyName = "LoSoRe";

            // PS5 specific settings
            PlayerSettings.PS5.contentId = "UP0000-CUSA12345_00-CASCADEZERO00000";
            PlayerSettings.PS5.masterVersion = "01.00";
            PlayerSettings.PS5.appVersion = "01.00";

            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            {
                throw new System.Exception($"PS5 build failed: {report.summary.result}");
            }
            Debug.Log($"PS5 build successful: {buildPath}");
        }

        public static void LinuxBuild()
        {
            var buildPath = "Build/Linux/CascadeZero";
            var options = new BuildPlayerOptions
            {
                scenes = GetEnabledScenes(),
                locationPathName = buildPath,
                target = BuildTarget.StandaloneLinux64,
                options = BuildOptions.None
            };

            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            {
                throw new System.Exception($"Linux build failed: {report.summary.result}");
            }
            Debug.Log($"Linux build successful: {buildPath}");
        }

        public static void MacBuild()
        {
            var buildPath = "Build/Mac/CascadeZero.app";
            var options = new BuildPlayerOptions
            {
                scenes = GetEnabledScenes(),
                locationPathName = buildPath,
                target = BuildTarget.StandaloneOSX,
                options = BuildOptions.None
            };

            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != UnityEditor.Build.Reporting.BuildResult.Succeeded)
            {
                throw new System.Exception($"Mac build failed: {report.summary.result}");
            }
            Debug.Log($"Mac build successful: {buildPath}");
        }
    }
}