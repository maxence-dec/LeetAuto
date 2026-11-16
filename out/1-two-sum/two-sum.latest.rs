use std::collections::HashMap;
impl Solution {
    pub fn two_sum(nums: Vec<i32>, target: i32) -> Vec<i32> {
        let mut diff_map = HashMap::new();

        for (i, &num) in nums.iter().enumerate() {
            let diff = target - num;
            if let Some(&index) = diff_map.get(&diff) {
                return vec![index as i32, i as i32];
            }
            diff_map.insert(num, i);
        }
        return vec![]
    }
}