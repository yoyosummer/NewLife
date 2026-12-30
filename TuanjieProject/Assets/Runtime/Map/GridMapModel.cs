using System;
using System.Collections.Generic;
using UnityEngine;

namespace NewLife.Map
{
    /// <summary>地图格子的互斥状态；每个地图内格子始终处于其中一个状态。</summary>
    public enum GridCellState
    {
        /// <summary>尚未解锁，不可进入。</summary>
        Locked,
        /// <summary>已解锁，可在未被物件占用时通行。</summary>
        Unlocked
    }

    /// <summary>
    /// 从 LiftTest 的 GridMapModel 移植。家具和摊位共用同一套占地校验，读档也必须校验。
    /// </summary>
    public sealed class GridMapModel
    {
        /// <summary>单个物件的占地描述：左下角锚点格、宽与高（单位均为格）。</summary>
        private sealed class Placement
        {
            public Vector2Int Anchor;
            public int Width;
            public int Height;
        }

        /// <summary>每格只允许放置一件物品。</summary>
        private readonly Placement[,] occupiedBy;
        /// <summary>格子解锁状态表；与占用表使用相同的地图尺寸。</summary>
        private readonly GridCellState[,] cellStates;
        /// <summary>物件 ID -> 占地描述，便于按物件整体进行移动与释放。</summary>
        private readonly Dictionary<string, Placement> placements = new Dictionary<string, Placement>();

        /// <summary>地图每条边的格数（地图为 GridSize × GridSize）。</summary>
        public int GridSize { get; }

        /// <summary>解锁状态发生变化时递增，供拖拽网格判断是否需要重建。</summary>
        public int UnlockVersion { get; private set; }

        /// <summary>创建指定边长的网格地图；边长必须大于 0。</summary>
        public GridMapModel(int gridSize)
        {
            if (gridSize < 1)
            {
                throw new ArgumentOutOfRangeException(nameof(gridSize));
            }

            GridSize = gridSize;
            occupiedBy = new Placement[gridSize, gridSize];
            cellStates = new GridCellState[gridSize, gridSize];
        }

        /// <summary>注册一个物件：校验 ID 唯一且目标矩形可放置后，一次性占据对应格子；失败返回 false。</summary>
        public bool TryPlace(string itemId, Vector2Int anchor, int width, int height)
        {
            if (string.IsNullOrEmpty(itemId) || placements.ContainsKey(itemId) || !CanPlace(itemId, anchor, width, height))
            {
                return false;
            }

            var placement = new Placement { Anchor = anchor, Width = width, Height = height };
            placements.Add(itemId, placement);
            SetOccupancy(placement, placement);
            return true;
        }

        /// <summary>判断指定矩形是否可放置：尺寸合法、在边界内，且不与忽略物件之外的任何占用冲突。</summary>
        public bool CanPlace(string ignoredItemId, Vector2Int anchor, int width, int height)
        {
            if (width < 1 || height < 1 || !IsInBounds(anchor, width, height))
                return false;

            Placement ignored = null;
            if (!string.IsNullOrEmpty(ignoredItemId))
                placements.TryGetValue(ignoredItemId, out ignored);

            for (var x = anchor.x; x < anchor.x + width; x++)
            for (var y = anchor.y; y < anchor.y + height; y++)
            {
                var owner = occupiedBy[x, y];
                if (cellStates[x, y] != GridCellState.Unlocked || (owner != null && owner != ignored))
                    return false;
            }
            return true;
        }

        public bool TryRemove(string itemId)
        {
            if (string.IsNullOrEmpty(itemId) || !placements.TryGetValue(itemId, out var placement))
                return false;

            SetOccupancy(placement, null);
            return placements.Remove(itemId);
        }

        /// <summary>把物件整体移动到新锚点：先释放旧占地再占用新占地，保证原子性；失败时保持原状。</summary>
        public bool TryMove(string itemId, Vector2Int targetAnchor)
        {
            Placement placement;
            if (string.IsNullOrEmpty(itemId) || !placements.TryGetValue(itemId, out placement) || !CanPlace(itemId, targetAnchor, placement.Width, placement.Height))
            {
                return false;
            }

            // 校验通过后先释放旧位置、再占用新位置，避免移动时被自己的旧占地误判为冲突
            SetOccupancy(placement, null);
            placement.Anchor = targetAnchor;
            SetOccupancy(placement, placement);
            return true;
        }

        /// <summary>判断某格是否被物件占用（越界视为未占用）。</summary>
        public bool IsOccupied(Vector2Int cell)
        {
            return IsInBounds(cell, 1, 1) && occupiedBy[cell.x, cell.y] != null;
        }

        /// <summary>读取某格状态；越界坐标返回 Locked。</summary>
        public GridCellState GetCellState(Vector2Int cell)
        {
            return IsInBounds(cell, 1, 1) ? cellStates[cell.x, cell.y] : GridCellState.Locked;
        }

        /// <summary>设置某格状态；坐标越界或状态值非法时返回 false。</summary>
        public bool SetCellState(Vector2Int cell, GridCellState state)
        {
            if (!IsInBounds(cell, 1, 1) || (state != GridCellState.Locked && state != GridCellState.Unlocked))
            {
                return false;
            }

            if (cellStates[cell.x, cell.y] != state)
            {
                cellStates[cell.x, cell.y] = state;
                UnlockVersion++;
            }
            return true;
        }

        /// <summary>解锁某格；坐标越界时返回 false。</summary>
        public bool UnlockCell(Vector2Int cell)
        {
            return SetCellState(cell, GridCellState.Unlocked);
        }

        /// <summary>判断某格是否已解锁；越界视为未解锁。</summary>
        public bool IsUnlocked(Vector2Int cell)
        {
            return GetCellState(cell) == GridCellState.Unlocked;
        }

        /// <summary>判断某格是否可走：在边界内、已解锁且未被占用。</summary>
        public bool IsWalkable(Vector2Int cell)
        {
            return IsInBounds(cell, 1, 1) && IsUnlocked(cell) && !IsOccupied(cell);
        }

        /// <summary>返回指定物件当前锚点格；物件不存在时抛异常。</summary>
        public Vector2Int GetAnchor(string itemId)
        {
            Placement placement;
            if (!placements.TryGetValue(itemId, out placement))
            {
                throw new KeyNotFoundException(itemId);
            }

            return placement.Anchor;
        }

        /// <summary>判断锚点 + 尺寸构成的矩形是否完全落在地图边界内。</summary>
        private bool IsInBounds(Vector2Int anchor, int width, int height)
        {
            return anchor.x >= 0 && anchor.y >= 0 && (long)anchor.x + width <= GridSize && (long)anchor.y + height <= GridSize;
        }

        private void SetOccupancy(Placement area, Placement owner)
        {
            for (var x = area.Anchor.x; x < area.Anchor.x + area.Width; x++)
            for (var y = area.Anchor.y; y < area.Anchor.y + area.Height; y++)
                occupiedBy[x, y] = owner;
        }
    }
}
