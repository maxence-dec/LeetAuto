public class Solution {
    public int[] RunningSum(int[] nums) {
        int sum = 0;
        return nums.Select(x => sum += x).ToArray();
    }
}