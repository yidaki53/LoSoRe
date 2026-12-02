using UnityEditor;
using UnityEngine;
using UnityEngine.SceneManagement;
using System.IO;
using System.Collections.Generic;
using CascadeZero.Editor;

namespace CascadeZero.Editor
{
    /// <summary>
    /// Unity Editor menu items for Cascade Zero.
    /// Provides one-click scene creation and build options.
    /// </summary>
    public static class BuildScript
    {
        private static string[] GetEnabledScenes()
        {
            var scenes = new List<string>();
            foreach (var scene in EditorBuildSettings.scenes)
            {
                if (scene.enabled) scenes.Add(scene.path);
            }
            return scenes.ToArray();
        }

        /// <summary>
        /// Create the Antechamber scene programmatically.
        /// No manual Unity Editor work needed!
        /// </summary>
        [MenuItem("Cascade Zero/Create Antechamber Scene")]
        public static void CreateAntechamberScene()
        {
            Debug.Log("=== Creating Antechamber Scene ===");

            var scenesPath = Path.Combine(Application.dataPath, "_Project", "Scenes");
            if (!Directory.Exists(scenesPath))
                Directory.CreateDirectory(scenesPath);

            var scene = SceneManager.CreateScene("Antechamber");
            SceneManager.SetActiveScene(scene);

            var setupGo = new GameObject("SceneSetup");
            var setup = setupGo.AddComponent<SceneSetup>();
            setup.SetupScene();

            var scenePath = Path.Combine(scenesPath, "Antechamber.unity");
            SceneManager.SaveScene(scene, scenePath);

            var scenesList = new List<EditorBuildSettingsScene>(EditorBuildSettings.scenes);
            scenesList.Add(new EditorBuildSettingsScene(scenePath, true));
            EditorBuildSettings.scenes = scenesList.ToArray();

            SceneManager.OpenScene(scenePath);

            Debug.Log($"=== Scene created: {scenePath} ===");
            EditorUtility.DisplayDialog("Scene Created", 
                "Antechamber scene created successfully!\nPress Play to test.", "OK");
        }

        [MenuItem("Cascade Zero/Create All M0 Scenes")]
        public static void CreateAllM0Scenes()
        {
            CreateAntechamberScene();
        }

        [MenuItem("Cascade Zero/Build/Steam Build")]
        public static void SteamBuild()
        {
            var options = new BuildPlayerOptions
            {
                scenes = GetEnabledScenes(),
                locationPathName = "Build/Steam/CascadeZero.exe",
                target = BuildTarget.StandaloneWindows64,
                options = BuildOptions.None
            };
            PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.Standalone, "com.losore.cascadezero");
            PlayerSettings.productName = "Cascade Zero";
            PlayerSettings.companyName = "LoSoRe";
            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != Build.Reporting.BuildResult.Succeeded)
                throw new System.Exception($"Steam build failed: {report.summary.result}");
            Debug.Log("Steam build successful");
        }

        [MenuItem("Cascade Zero/Build/Linux Build")]
        public static void LinuxBuild()
        {
            var options = new BuildPlayerOptions
            {
                scenes = GetEnabledScenes(),
                locationPathName = "Build/Linux/CascadeZero",
                target = BuildTarget.StandaloneLinux64,
                options = BuildOptions.None
            };
            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != Build.Reporting.BuildResult.Succeeded)
                throw new System.Exception($"Linux build failed: {report.summary.result}");
            Debug.Log("Linux build successful");
        }

        [MenuItem("Cascade Zero/Build/Mac Build")]
        public static void MacBuild()
        {
            var options = new BuildPlayerOptions
            {
                scenes = GetEnabledScenes(),
                locationPathName = "Build/Mac/CascadeZero.app",
                target = BuildTarget.StandaloneOSX,
                options = BuildOptions.None
            };
            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != Build.Reporting.BuildResult.Succeeded)
                throw new System.Exception($"Mac build failed: {report.summary.result}");
            Debug.Log("Mac build successful");
        }

        [MenuItem("Cascade Zero/Build/PS5 Build")]
        public static void PS5Build()
        {
            var options = new BuildPlayerOptions
            {
                scenes = GetEnabledScenes(),
                locationPathName = "Build/PS5",
                target = BuildTarget.PS5,
                options = BuildOptions.None
            };
            PlayerSettings.SetApplicationIdentifier(BuildTargetGroup.PS5, "com.losore.cascadezero");
            PlayerSettings.PS5.contentId = "UP0000-CUSA12345_00-CASCADEZERO00000";
            var report = BuildPipeline.BuildPlayer(options);
            if (report.summary.result != Build.Reporting.BuildResult.Succeeded)
                throw new System.Exception($"PS5 build failed: {report.summary.result}");
            Debug.Log("PS5 build successful");
        }
    }
}