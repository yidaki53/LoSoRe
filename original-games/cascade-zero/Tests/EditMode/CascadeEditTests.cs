using NUnit.Framework;
using UnityEngine;

namespace CascadeZero.Tests.EditMode
{
    public class CascadeEditTests
    {
        [Test]
        public void TileTypeEnumHasCorrectValues()
        {
            var values = System.Enum.GetValues(typeof(TileType));
            Assert.AreEqual(14, values.Length, "Should have 14 TileType values (including None and Max)");
            
            Assert.AreEqual(TileType.None, 0);
            Assert.AreEqual(TileType.Prime, 1);
            Assert.AreEqual(TileType.Anchor, 2);
            Assert.AreEqual(TileType.Echo, 3);
            Assert.AreEqual(TileType.Fork, 4);
            Assert.AreEqual(TileType.Gate, 5);
            Assert.AreEqual(TileType.Ghost, 6);
            Assert.AreEqual(TileType.Nova, 7);
            Assert.AreEqual(TileType.Polar, 8);
            Assert.AreEqual(TileType.Seed, 9);
            Assert.AreEqual(TileType.Spring, 10);
            Assert.AreEqual(TileType.Vector, 11);
            Assert.AreEqual(TileType.Zero, 12);
            Assert.AreEqual(TileType.Max, 13);
        }
        
        [Test]
        public void DeterministicRNG_InitWithSameSeed_ProducesSameSequence()
        {
            var rng1 = new DeterministicRNG(42);
            var rng2 = new DeterministicRNG(42);
            
            for (int i = 0; i < 1000; i++)
            {
                int val1 = rng1.NextInt(0, 1000);
                int val2 = rng2.NextInt(0, 1000);
                Assert.AreEqual(val1, val2, $"Mismatch at index {i}");
            }
        }
        
        [Test]
        public void CascadeEvent_InitializesCorrectly()
        {
            var system = new GameObject("CascadeSystem").AddComponent<CascadeSystem>();
            var eventObj = ScriptableObject.CreateInstance<CascadeEvent>();
            
            eventObj.Initialize(system, new Vector2(5, 5), TileType.Prime);
            
            Assert.AreEqual(system, eventObj.System, "System reference should be set");
            Assert.AreEqual(new Vector2(5, 5), eventObj.Position, "Position should be set");
            Assert.AreEqual(TileType.Prime, eventObj.TileType, "TileType should be set");
        }
        
        [Test]
        public void ChamberJson_ValidatesCorrectly()
        {
            // Load the chamber JSON from Resources
            var textAsset = Resources.Load<TextAsset>("StreamingAssets/Chambers/chamber_00_antechamber");
            Assert.IsNotNull(textAsset, "Chamber JSON should be loadable from Resources");
            
            var json = textAsset.text;
            var chamber = JsonUtility.FromJson<ChamberData>(json);
            
            Assert.IsNotNull(chamber, "Chamber data should deserialize");
            Assert.AreEqual("antechamber", chamber.chamberId);
            Assert.AreEqual(10, chamber.gridWidth);
            Assert.AreEqual(8, chamber.gridHeight);
            Assert.AreEqual(11, chamber.tiles.Count);
            Assert.AreEqual(1, chamber.cores.Count);
            Assert.AreEqual(1, chamber.ember.Count);
        }
        
        [Test]
        public void MemoryFragmentJson_ValidatesCorrectly()
        {
            var textAsset = Resources.Load<TextAsset>("StreamingAssets/MemoryFragments/fragment_00_antechamber_awakening");
            Assert.IsNotNull(textAsset, "Fragment JSON should be loadable from Resources");
            
            var json = textAsset.text;
            var fragment = JsonUtility.FromJson<MemoryFragmentData>(json);
            
            Assert.IsNotNull(fragment, "Fragment data should deserialize");
            Assert.AreEqual("antechamber_awakening", fragment.fragmentId);
            Assert.IsNotEmpty(fragment.transcript);
            Assert.GreaterOrEqual(fragment.transcript.Length, 100);
        }
    }
    
    // Data classes for JSON deserialization
    [System.Serializable]
    public class ChamberData
    {
        public string chamberId;
        public int gridWidth;
        public int gridHeight;
        public System.Collections.Generic.List<TileData> tiles;
        public System.Collections.Generic.List<CoreData> cores;
        public System.Collections.Generic.List<EmberData> ember;
    }
    
    [System.Serializable]
    public class TileData
    {
        public int x;
        public int y;
        public string type;
    }
    
    [System.Serializable]
    public class CoreData
    {
        public int x;
        public int y;
        public string state;
    }
    
    [System.Serializable]
    public class EmberData
    {
        public int x;
        public int y;
    }
    
    [System.Serializable]
    public class MemoryFragmentData
    {
        public string fragmentId;
        public string transcript;
        public string audioClip;
    }
}