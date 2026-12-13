using UnityEditor;
using UnityEngine;
using System.IO;

public class BuildScript
{
    [MenuItem("Build/Build Linux")]
    public static void BuildLinux()
    {
        string buildPath = "Build/Linux/CascadeZero";
        string[] scenes = { "Assets/_Project/Scenes/Antechamber.unity" };
        
        // Ensure build directory exists
        Directory.CreateDirectory(Path.GetDirectoryName(buildPath));
        
        // Build player
        BuildPipeline.BuildPlayer(scenes, buildPath, BuildTarget.StandaloneLinux64, BuildOptions.None);
        
        Debug.Log("Build completed successfully!");
    }
    
    [MenuItem("Build/Build Windows")]
    public static void BuildWindows()
    {
        string buildPath = "Build/Windows/CascadeZero.exe";
        string[] scenes = { "Assets/_Project/Scenes/Antechamber.unity" };
        
        Directory.CreateDirectory(Path.GetDirectoryName(buildPath));
        BuildPipeline.BuildPlayer(scenes, buildPath, BuildTarget.StandaloneWindows64, BuildOptions.None);
        
        Debug.Log("Windows build completed successfully!");
    }
    
    [MenuItem("Build/Build macOS")]
    public static void BuildMacOS()
    {
        string buildPath = "Build/macOS/CascadeZero.app";
        string[] scenes = { "Assets/_Project/Scenes/Antechamber.unity" };
        
        Directory.CreateDirectory(Path.GetDirectoryName(buildPath));
        BuildPipeline.BuildPlayer(scenes, buildPath, BuildTarget.StandaloneOSX, BuildOptions.None);
        
        Debug.Log("macOS build completed successfully!");
    }
}