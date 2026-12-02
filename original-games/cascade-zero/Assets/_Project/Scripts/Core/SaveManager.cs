using UnityEngine;
using System.Collections.Generic;
using System.IO;
using System;

namespace CascadeZero.Core
{
    /// <summary>
    /// Save/Load system for Cascade Zero.
    /// Persists chamber completion, fragment collection, and settings.
    /// Uses JSON serialization for cross-platform compatibility.
    /// </summary>
    public class SaveManager : MonoBehaviour
    {
        public static SaveManager Instance { get; private set; }

        private string savePath => Path.Combine(Application.persistentDataPath, "cascade_zero_save.json");
        private SaveData currentSave;

        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
                DontDestroyOnLoad(gameObject);
                LoadSave();
            }
            else { Destroy(gameObject); return; }
        }

        private void LoadSave()
        {
            if (File.Exists(savePath))
            {
                try
                {
                    var json = File.ReadAllText(savePath);
                    currentSave = JsonUtility.FromJson<SaveData>(json);
                    Debug.Log($"Save loaded: {currentSave.completedChambers.Count} chambers complete");
                }
                catch (Exception e) { Debug.LogError($"Failed to load save: {e.Message}"); currentSave = new SaveData(); }
            }
            else { currentSave = new SaveData(); Debug.Log("No save file found, starting fresh"); }
        }

        public void Save()
        {
            try
            {
                var json = JsonUtility.ToJson(currentSave, true);
                File.WriteAllText(savePath, json);
                Debug.Log("Game saved.");
            }
            catch (Exception e) { Debug.LogError($"Failed to save: {e.Message}"); }
        }

        public void SaveChamberComplete(string chamberId)
        {
            if (!currentSave.completedChambers.Contains(chamberId))
            {
                currentSave.completedChambers.Add(chamberId);
                currentSave.lastPlayed = DateTime.Now.ToString();
                Save();
                Debug.Log($"Chamber {chamberId} saved as complete.");
            }
        }

        public void SaveFragmentCollected(string fragmentId)
        {
            if (!currentSave.collectedFragments.Contains(fragmentId))
            {
                currentSave.collectedFragments.Add(fragmentId);
                Save();
            }
        }

        public bool IsChamberComplete(string chamberId) => currentSave.completedChambers.Contains(chamberId);
        public int GetCompletedCount() => currentSave.completedChambers.Count;
        public int GetFragmentCount() => currentSave.collectedFragments.Count;

        public void DeleteSave()
        {
            if (File.Exists(savePath)) { File.Delete(savePath); Debug.Log("Save deleted."); }
            currentSave = new SaveData();
        }
    }

    [System.Serializable]
    public class SaveData
    {
        public List<string> completedChambers = new List<string>();
        public List<string> collectedFragments = new List<string>();
        public string lastPlayed = "";
        public int totalPlayTime = 0;
        public string version = "0.1.0";
    }
}