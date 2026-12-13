using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using System;
using CascadeZero.Core;
using CascadeZero.Gameplay.Grid;
using CascadeZero.Gameplay.Cascade;
using CascadeZero.Gameplay.Player;
using CascadeZero.Gameplay.Narrative;

public class SceneSetup : EditorWindow
{
    [MenuItem("Cascade Zero/Create Antechamber Scene")]
    public static void CreateAntechamberScene()
    {
        // Create or get the scene
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
        
        // Create Main Camera
        var camera = new GameObject("Main Camera");
        camera.tag = "MainCamera";
        camera.AddComponent<Camera>();
        // Add URP camera component using type string
        var urpCameraType = Type.GetType("UnityEngine.Rendering.Universal.UniversalRenderPipelineCamera, Unity.RenderPipelines.Universal.Runtime");
        if (urpCameraType != null)
        {
            camera.AddComponent(urpCameraType);
        }
        camera.transform.position = new Vector3(0, 0, -10);
        
        // Create Directional Light
        var light = new GameObject("Directional Light");
        var dirLight = light.AddComponent<Light>();
        dirLight.type = LightType.Directional;
        dirLight.intensity = 1f;
        dirLight.shadows = LightShadows.Soft;
        light.transform.rotation = Quaternion.Euler(50, -30, 0);
        light.transform.position = new Vector3(0, 3, 0);
        // Add URP light data using type string
        var urpLightType = Type.GetType("UnityEngine.Rendering.Universal.UniversalAdditionalLightData, Unity.RenderPipelines.Universal.Runtime");
        if (urpLightType != null)
        {
            light.AddComponent(urpLightType);
        }
        
        // Create GameManager
        var gameManager = new GameObject("GameManager");
        gameManager.AddComponent<GameManager>();
        
        // Create TileGrid
        var tileGrid = new GameObject("TileGrid");
        tileGrid.AddComponent<TileGrid>();
        
        // Create CascadeSystem
        var cascadeSystem = new GameObject("CascadeSystem");
        cascadeSystem.AddComponent<CascadeSystem>();
        
        // Create Ember
        var ember = new GameObject("Ember");
        ember.AddComponent<EmberController>();
        ember.AddComponent<SpriteRenderer>();
        ember.AddComponent<Rigidbody2D>();
        ember.AddComponent<BoxCollider2D>();
        
        // Create CoreActivator
        var coreActivator = new GameObject("CoreActivator");
        coreActivator.AddComponent<CoreActivator>();
        
        // Create MemoryFragmentPlayer
        var memoryPlayer = new GameObject("MemoryFragmentPlayer");
        memoryPlayer.AddComponent<MemoryFragmentPlayer>();
        
        // Create CascadeVisualizer
        var cascadeVisualizer = new GameObject("CascadeVisualizer");
        cascadeVisualizer.AddComponent<CascadeVisualizer>();
        
        // Create TutorialManager
        var tutorialManager = new GameObject("TutorialManager");
        tutorialManager.AddComponent<TutorialManager>();
        
        // Create OrioDialogue
        var orioDialogue = new GameObject("OrioDialogue");
        orioDialogue.AddComponent<OrioDialogue>();
        
        // Save the scene
        EditorSceneManager.SaveScene(scene, "Assets/_Project/Scenes/Antechamber.unity");
        
        Debug.Log("Antechamber scene created successfully!");
    }
}