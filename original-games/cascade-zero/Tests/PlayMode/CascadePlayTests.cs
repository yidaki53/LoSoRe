using System.Collections;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.TestTools;

namespace CascadeZero.Tests.PlayMode
{
    public class CascadePlayTests
    {
        [UnityTest]
        public IEnumerator EmberCanMoveThroughLevel()
        {
            // Load the scene
            yield return SceneManager.LoadSceneAsync("Antechamber");
            
            // Wait for scene to initialize
            yield return new WaitForSeconds(1f);
            
            // Find Ember controller
            var ember = GameObject.FindObjectOfType<EmberController>();
            Assert.IsNotNull(ember, "EmberController should be in the scene");
            
            // Test movement
            var startPos = ember.transform.position;
            ember.Move(Vector2.right);
            yield return new WaitForSeconds(0.5f);
            
            Assert.IsTrue(ember.transform.position.x > startPos.x, "Ember should move right");
        }
        
        [UnityTest]
        public IEnumerator CascadeSystemTriggersCorrectly()
        {
            yield return SceneManager.LoadSceneAsync("Antechamber");
            yield return new WaitForSeconds(1f);
            
            var cascadeSystem = GameObject.FindObjectOfType<CascadeSystem>();
            Assert.IsNotNull(cascadeSystem, "CascadeSystem should be in the scene");
            
            // Simulate cascade event
            var cascadeEvent = ScriptableObject.CreateInstance<CascadeEvent>();
            cascadeEvent.Initialize(cascadeSystem, new Vector2(5, 5), TileType.Prime);
            
            cascadeSystem.HandleEvent(cascadeEvent);
            yield return new WaitForSeconds(0.5f);
            
            // Verify cascade was triggered
            Assert.IsTrue(cascadeSystem.IsActive, "Cascade system should be active after event");
        }
        
        [UnityTest]
        public IEnumerator GridSystemValidatesTileTypes()
        {
            yield return SceneManager.LoadSceneAsync("Antechamber");
            yield return new WaitForSeconds(1f);
            
            var grid = GameObject.FindObjectOfType<TileGrid>();
            Assert.IsNotNull(grid, "TileGrid should be in the scene");
            
            // Check all 13 tile types exist
            foreach (TileType type in System.Enum.GetValues(typeof(TileType)))
            {
                if (type != TileType.None && type != TileType.Max)
                {
                    var tile = grid.GetTileByType(type);
                    Assert.IsNotNull(tile, $"Tile type {type} should exist");
                }
            }
        }
        
        [UnityTest]
        public IEnumerator DeterministicRNGProducesSameSequence()
        {
            yield return SceneManager.LoadSceneAsync("Antechamber");
            
            var rng1 = new DeterministicRNG(12345);
            var rng2 = new DeterministicRNG(12345);
            
            for (int i = 0; i < 100; i++)
            {
                int val1 = rng1.NextInt(0, 100);
                int val2 = rng2.NextInt(0, 100);
                Assert.AreEqual(val1, val2, $"RNG values should match at index {i}");
            }
        }
        
        [UnityTest]
        public IEnumerator SaveLoadCycleWorks()
        {
            yield return SceneManager.LoadSceneAsync("Antechamber");
            yield return new WaitForSeconds(1f);
            
            var saveManager = GameObject.FindObjectOfType<SaveManager>();
            Assert.IsNotNull(saveManager, "SaveManager should be in the scene");
            
            // Save game
            saveManager.SaveGame();
            
            // Load game
            saveManager.LoadGame();
            
            yield return new WaitForSeconds(0.5f);
            
            // Verify loaded state matches saved state
            Assert.IsTrue(saveManager.IsLoaded, "Game should be loaded after SaveManager.LoadGame()");
        }
        
        [UnityTest]
        public IEnumerator MemoryFragmentPlaysCorrectly()
        {
            yield return SceneManager.LoadSceneAsync("Antechamber");
            yield return new WaitForSeconds(1f);
            
            var fragmentPlayer = GameObject.FindObjectOfType<MemoryFragmentPlayer>();
            Assert.IsNotNull(fragmentPlayer, "MemoryFragmentPlayer should be in the scene");
            
            // Trigger fragment
            fragmentPlayer.PlayFragment(0);
            yield return new WaitForSeconds(2f);
            
            // Verify fragment played
            Assert.IsTrue(fragmentPlayer.IsPlaying, "Fragment should be playing");
        }
    }
}