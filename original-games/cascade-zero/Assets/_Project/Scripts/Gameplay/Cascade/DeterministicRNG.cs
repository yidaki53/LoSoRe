using System;
using System.Collections.Generic;
using UnityEngine;
using CascadeZero.Gameplay.Grid;
using CascadeZero.ScriptableObjects;

namespace CascadeZero.Gameplay.Cascade
{
    public struct ToppleEvent
    {
        public Vector2Int tilePosition;
        public Direction fallDirection;
        public float delay;
        public TileType triggerType;
        public List<Vector2Int> affectedTiles;

        public ToppleEvent(Vector2Int pos, Direction dir, float d, TileType type)
        {
            tilePosition = pos;
            fallDirection = dir;
            delay = d;
            triggerType = type;
            affectedTiles = new List<Vector2Int>();
        }
    }

    [System.Serializable]
    public class GridState
    {
        public int width;
        public int height;
        public TileData[,] tiles;
        public Vector2Int playerPosition;
        public Vector2Int exitPosition;
        public Vector2Int startTile;
        public Vector2Int endTile;

        public TileData GetTile(Vector2Int pos)
        {
            if (pos.x < 0 || pos.x >= width || pos.y < 0 || pos.y >= height)
                return null;
            return tiles[pos.x, pos.y];
        }

        public bool HasTile(Vector2Int pos)
        {
            return GetTile(pos) != null;
        }

        public void SetTile(Vector2Int pos, TileData data)
        {
            if (pos.x >= 0 && pos.x < width && pos.y >= 0 && pos.y < height)
                tiles[pos.x, pos.y] = data;
        }

        public void RemoveTile(Vector2Int pos)
        {
            if (pos.x >= 0 && pos.x < width && pos.y >= 0 && pos.y < height)
                tiles[pos.x, pos.y] = null;
        }
    }

    [System.Serializable]
    public class TileData
    {
        public TileType type;
        public Direction rotation;
        public bool isPermanent;
        public bool hasToppled;
        public float delayTimer;
    }

    /// <summary>
    /// Xoshiro256** - deterministic random number generator.
    /// Same seed always produces same sequence.
    /// </summary>
    public struct DeterministicRNG
    {
        private ulong s0, s1, s2, s3;

        public DeterministicRNG(uint seed)
        {
            unchecked
            {
                ulong z = (ulong)seed + 0x9E3779B97F4A7C15;
                z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9;
                z = (z ^ (z >> 27)) * 0x94D049BB133111EB;
                s0 = z ^ (z >> 31);

                z = (ulong)seed + 0x9E3779B97F4A7C15 * 2;
                z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9;
                z = (z ^ (z >> 27)) * 0x94D049BB133111EB;
                s1 = z ^ (z >> 31);

                z = (ulong)seed + 0x9E3779B97F4A7C15 * 3;
                z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9;
                z = (z ^ (z >> 27)) * 0x94D049BB133111EB;
                s2 = z ^ (z >> 31);

                z = (ulong)seed + 0x9E3779B97F4A7C15 * 4;
                z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9;
                z = (z ^ (z >> 27)) * 0x94D049BB133111EB;
                s3 = z ^ (z >> 31);
            }
        }

        public uint NextUInt()
        {
            ulong result = RotateLeft(s0 + s3, 23) + s0;
            ulong t = s1 << 17;

            s2 ^= s0;
            s3 ^= s1;
            s1 ^= s2;
            s0 ^= s3;
            s2 ^= t;
            s3 = RotateLeft(s3, 45);

            return (uint)result;
        }

        public float NextFloat()
        {
            return NextUInt() / 4294967296f;
        }

        public float Range(float min, float max)
        {
            return min + NextFloat() * (max - min);
        }

        private static ulong RotateLeft(ulong x, int k)
        {
            return (x << k) | (x >> (64 - k));
        }
    }}
