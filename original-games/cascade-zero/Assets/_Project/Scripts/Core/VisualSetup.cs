using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using CascadeZero.Gameplay.Grid;
using CascadeZero.Gameplay.Player;
using CascadeZero.Gameplay.Cascade;
using CascadeZero.Core;
using CascadeZero.ScriptableObjects;

namespace CascadeZero.Core
{
    // UNIQUE_MARKER_VISUAL_SETUP_COMPILED
    /// <summary>
    /// Runtime visual setup - creates placeholder sprites and configures rendering for the M0 prototype.
    /// This ensures the game is visible even without artist-created assets.
    /// </summary>
    public class VisualSetup : MonoBehaviour
    {
        [Header("References")]
        [SerializeField] private EmberController emberController;
        [SerializeField] private TileGrid tileGrid;
        [SerializeField] private Camera mainCamera;
        [SerializeField] private CascadeVisualizer cascadeVisualizer;
        
        [Header("Colors")]
        [SerializeField] private Color emberColor = new Color(1f, 0.5f, 0.1f, 1f);
        [SerializeField] private Color tileColor = new Color(0.3f, 0.5f, 0.8f, 1f);
        [SerializeField] private Color permanentTileColor = new Color(0.5f, 0.4f, 0.2f, 1f);
        [SerializeField] private Color backgroundColor = new Color(0.05f, 0.05f, 0.1f, 1f);
        
        private Texture2D emberTexture;
        private Texture2D tileTexture;
        private Texture2D permanentTileTexture;
        
        private void Awake()
        {
            Debug.Log("[VisualSetup] Awake - Starting visual setup");
            
            if (emberController == null) emberController = FindFirstObjectByType<EmberController>();
            if (tileGrid == null) tileGrid = FindFirstObjectByType<TileGrid>();
            if (mainCamera == null) mainCamera = Camera.main;
            if (cascadeVisualizer == null) cascadeVisualizer = FindFirstObjectByType<CascadeVisualizer>();
            
            Debug.Log($"[VisualSetup] Found: Ember={emberController != null}, TileGrid={tileGrid != null}, Camera={mainCamera != null}, CascadeViz={cascadeVisualizer != null}");
            
            CreateTilePhysicsAssets();
            CreatePlaceholderSprites();
            SetupCamera();
            AssignSprites();
            
            Debug.Log("[VisualSetup] Setup complete");
        }
        
        private void CreateTilePhysicsAssets()
        {
            if (tileGrid == null) return;
            
            // Create TilePhysics for Prime tiles
            var primePhysics = ScriptableObject.CreateInstance<TilePhysics>();
            primePhysics.type = TileType.Prime;
            primePhysics.mass = 1f;
            primePhysics.friction = 0.3f;
            primePhysics.bounciness = 0f;
            
            // Create TilePhysics for Anchor tiles
            var anchorPhysics = ScriptableObject.CreateInstance<TilePhysics>();
            anchorPhysics.type = TileType.Anchor;
            anchorPhysics.mass = 2f;
            anchorPhysics.friction = 0.5f;
            anchorPhysics.bounciness = 0f;
            anchorPhysics.crushesBelow = true;
            
            // Create prefabs with SpriteRenderers for each tile type
            var primePrefab = CreateTilePrefab("PrimeTilePrefab", primePhysics, tileColor);
            var anchorPrefab = CreateTilePrefab("AnchorTilePrefab", anchorPhysics, permanentTileColor);
            
            primePhysics.prefab = primePrefab;
            anchorPhysics.prefab = anchorPrefab;
            
            // Assign to TileGrid
            tileGrid.tilePhysicsLibrary = new TilePhysics[] { primePhysics, anchorPhysics };
            
            // Rebuild physics lookup since TileGrid.Awake() already ran
            var buildPhysicsLookup = tileGrid.GetType().GetMethod("BuildPhysicsLookup", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
            if (buildPhysicsLookup != null)
            {
                buildPhysicsLookup.Invoke(tileGrid, null);
                Debug.Log("[VisualSetup] Rebuilt TileGrid physics lookup");
            }
            
            Debug.Log("[VisualSetup] Created TilePhysics assets for Prime and Anchor tiles");
        }
        
        private GameObject CreateTilePrefab(string name, TilePhysics physics, Color color)
        {
            var obj = new GameObject(name);
            obj.transform.localScale = Vector3.one; // 1 unit per tile
            
            // Add SpriteRenderer with placeholder sprite
            var renderer = obj.AddComponent<SpriteRenderer>();
            var tex = CreateSquareTexture(32, color, Color.white, 2);
            var sprite = Sprite.Create(tex, new Rect(0, 0, 32, 32), new Vector2(0.5f, 0.5f), 32f);
            renderer.sprite = sprite;
            renderer.sortingOrder = 5;
            
            // Add Tile component
            var tile = obj.AddComponent<Tile>();
            tile.SetPhysics(physics);
            
            // Add BoxCollider2D
            var collider = obj.AddComponent<BoxCollider2D>();
            collider.size = Vector2.one;
            
            return obj;
        }
        
        private void CreatePlaceholderSprites()
        {
            emberTexture = CreateCircleTexture(32, emberColor);
            tileTexture = CreateSquareTexture(32, tileColor, Color.white, 2);
            permanentTileTexture = CreateSquareTexture(32, permanentTileColor, Color.white, 2);
        }
        
        private Texture2D CreateCircleTexture(int size, Color color)
        {
            var tex = new Texture2D(size, size, TextureFormat.RGBA32, false);
            tex.filterMode = FilterMode.Point;
            tex.wrapMode = TextureWrapMode.Clamp;
            
            var center = size / 2f;
            var radius = size / 2f - 2;
            
            for (int x = 0; x < size; x++)
            {
                for (int y = 0; y < size; y++)
                {
                    float dx = x - center;
                    float dy = y - center;
                    float dist = Mathf.Sqrt(dx * dx + dy * dy);
                    
                    if (dist <= radius)
                    {
                        float alpha = 1f - (dist / radius) * 0.3f;
                        tex.SetPixel(x, y, new Color(color.r, color.g, color.b, alpha));
                    }
                    else
                    {
                        tex.SetPixel(x, y, Color.clear);
                    }
                }
            }
            
            tex.Apply();
            return tex;
        }
        
        private Texture2D CreateSquareTexture(int size, Color fillColor, Color borderColor, int borderWidth)
        {
            var tex = new Texture2D(size, size, TextureFormat.RGBA32, false);
            tex.filterMode = FilterMode.Point;
            tex.wrapMode = TextureWrapMode.Clamp;
            
            for (int x = 0; x < size; x++)
            {
                for (int y = 0; y < size; y++)
                {
                    bool isBorder = x < borderWidth || x >= size - borderWidth || 
                                   y < borderWidth || y >= size - borderWidth;
                    
                    if (isBorder)
                    {
                        tex.SetPixel(x, y, borderColor);
                    }
                    else
                    {
                        tex.SetPixel(x, y, fillColor);
                    }
                }
            }
            
            tex.Apply();
            return tex;
        }
        
        private void SetupCamera()
        {
            if (mainCamera == null) return;
            
            mainCamera.orthographic = true;
            mainCamera.orthographicSize = 10f;
            
            mainCamera.transform.position = new Vector3(9.5f, 7f, -10f);
            
            mainCamera.clearFlags = CameraClearFlags.SolidColor;
            mainCamera.backgroundColor = backgroundColor;
            
            var urpCamera = mainCamera.GetUniversalAdditionalCameraData();
            if (urpCamera != null)
            {
                urpCamera.renderType = CameraRenderType.Base;
                urpCamera.requiresDepthTexture = false;
                // requiresOpaqueTexture was removed in newer URP versions
            }
        }
        
        private void AssignSprites()
        {
            if (emberController != null)
            {
                var emberRenderer = emberController.GetComponent<SpriteRenderer>();
                if (emberRenderer != null && emberTexture != null)
                {
                    var sprite = Sprite.Create(emberTexture, new Rect(0, 0, 32, 32), new Vector2(0.5f, 0.5f), 32f);
                    emberRenderer.sprite = sprite;
                    emberRenderer.color = Color.white;
                    emberRenderer.sortingOrder = 10;
                }
            }
        }
        
        private void Start()
        {
            if (tileGrid != null)
            {
                InvokeRepeating(nameof(AssignTileSprites), 0.5f, 0.5f);
            }
        }
        
        private void AssignTileSprites()
        {
            if (tileGrid == null) return;
            
            int totalTiles = 0;
            int tilesWithRenderer = 0;
            int tilesWithSprite = 0;
            int tilesAssigned = 0;
            bool foundAny = false;
            
            for (int x = 0; x < tileGrid.Width; x++)
            {
                for (int y = 0; y < tileGrid.Height; y++)
                {
                    var tile = tileGrid.GetTile(new Vector2Int(x, y));
                    if (tile != null)
                    {
                        totalTiles++;
                        var renderer = tile.GetComponent<SpriteRenderer>();
                        if (renderer != null)
                        {
                            tilesWithRenderer++;
                            if (renderer.sprite != null)
                            {
                                tilesWithSprite++;
                            }
                            else
                            {
                                foundAny = true;
                                Texture2D tex = tile.IsPermanent ? permanentTileTexture : tileTexture;
                                if (tex != null)
                                {
                                    var sprite = Sprite.Create(tex, new Rect(0, 0, 32, 32), new Vector2(0.5f, 0.5f), 32f);
                                    renderer.sprite = sprite;
                                    renderer.sortingOrder = tile.ZDepth * 10 + 5;
                                    tilesAssigned++;
                                }
                            }
                        }
                    }
                }
            }
            
            Debug.Log($"[VisualSetup] Tile check: {totalTiles} total tiles, {tilesWithRenderer} with renderers, {tilesWithSprite} with sprites, {tilesAssigned} newly assigned");
            
            // Debug: Log first tile position
            if (totalTiles > 0)
            {
                var firstTile = tileGrid.GetTile(new Vector2Int(5, 10)); // First Prime tile
                if (firstTile != null)
                {
                    Debug.Log($"[VisualSetup] First tile position: {firstTile.transform.position}, scale: {firstTile.transform.localScale}");
                    Debug.Log($"[VisualSetup] Camera position: {mainCamera.transform.position}, ortho size: {mainCamera.orthographicSize}");
                }
            }
            
            if (cascadeVisualizer != null)
            {
                cascadeVisualizer.MainCamera = mainCamera;
            }
            
            // Stop when all tiles have sprites
            bool allTilesHaveSprites = totalTiles > 0 && tilesWithSprite == totalTiles;
            
            if (foundAny && tilesAssigned > 0)
            {
                CancelInvoke(nameof(AssignTileSprites));
                Debug.Log("[VisualSetup] All tile sprites assigned, stopping periodic check");
            }
            else if (allTilesHaveSprites)
            {
                CancelInvoke(nameof(AssignTileSprites));
                Debug.Log("[VisualSetup] All tiles already have sprites, stopping periodic check");
            }
            else if (totalTiles > 0 && tilesWithRenderer == 0)
            {
                Debug.LogWarning("[VisualSetup] Tiles exist but none have SpriteRenderers!");
            }
            else if (totalTiles == 0)
            {
                Debug.Log("[VisualSetup] No tiles found yet, waiting...");
            }
        }
        
        private void OnDestroy()
        {
            if (emberTexture != null) Destroy(emberTexture);
            if (tileTexture != null) Destroy(tileTexture);
            if (permanentTileTexture != null) Destroy(permanentTileTexture);
        }
    }
}