using NewLife.Map;
using NUnit.Framework;
using UnityEngine;

namespace NewLife.Tests
{
    public class GridMapTests
    {
        private GridMapModel grid;

        [SetUp]
        public void SetUp()
        {
            grid = new GridMapModel(5);
            for (int x = 0; x < 5; x++)
            for (int y = 0; y < 4; y++)
                grid.UnlockCell(new Vector2Int(x, y));
        }

        [Test]
        public void RejectsLockedCellsAndOutOfBounds()
        {
            Assert.IsFalse(grid.TryPlace("bed", new Vector2Int(0, 3), 2, 2));
            Assert.IsFalse(grid.TryPlace("bed", new Vector2Int(4, 0), 2, 1));
            Assert.IsFalse(grid.TryPlace("bed", Vector2Int.zero, 0, 1));
            Assert.IsTrue(grid.TryPlace("bed", new Vector2Int(3, 2), 2, 2));
        }

        [Test]
        public void CannotDuplicateAnItemOrOverlapAnother()
        {
            Assert.IsTrue(grid.TryPlace("cart", Vector2Int.zero, 2, 2));
            Assert.IsFalse(grid.TryPlace("cart", new Vector2Int(2, 2), 1, 1));
            Assert.IsFalse(grid.TryPlace("box", Vector2Int.one, 1, 1));
        }

        [Test]
        public void MoveCanReuseItsOwnCells()
        {
            grid.TryPlace("cart", Vector2Int.zero, 2, 2);
            Assert.IsTrue(grid.TryMove("cart", Vector2Int.right));
            Assert.IsTrue(grid.IsWalkable(Vector2Int.zero));
            Assert.IsTrue(grid.IsOccupied(Vector2Int.one));
            Assert.IsTrue(grid.IsOccupied(new Vector2Int(2, 1)));
        }

        [Test]
        public void FailedMovePreservesOriginalFootprint()
        {
            grid.TryPlace("bed", Vector2Int.zero, 2, 2);
            grid.TryPlace("desk", new Vector2Int(2, 0), 2, 1);
            Assert.IsFalse(grid.TryMove("bed", Vector2Int.right));
            Assert.AreEqual(Vector2Int.zero, grid.GetAnchor("bed"));
            Assert.IsFalse(grid.IsWalkable(Vector2Int.zero));
            Assert.IsTrue(grid.IsWalkable(new Vector2Int(2, 1)));
        }

        [Test]
        public void PackingUpReleasesSpaceOnlyOnce()
        {
            grid.TryPlace("cart", Vector2Int.zero, 2, 2);
            Assert.IsTrue(grid.TryRemove("cart"));
            Assert.IsFalse(grid.TryRemove("cart"));
            Assert.IsTrue(grid.TryPlace("table", Vector2Int.zero, 2, 2));
        }
    }
}
