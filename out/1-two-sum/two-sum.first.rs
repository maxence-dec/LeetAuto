impl Solution {
    pub fn two_sum(nums: Vec<i32>, target: i32) -> Vec<i32> {
        let mut a: usize = 0;
        let mut b: usize = 0;
        
        while a < nums.len() {
            b = a+1;
            while b < nums.len() {
                if nums[a] + nums[b] == target {
                    return vec![a as i32, b as i32];
                }
                b+=1;
            }
            a+=1;
        }
        return vec![a as i32, b as i32]
    }
}