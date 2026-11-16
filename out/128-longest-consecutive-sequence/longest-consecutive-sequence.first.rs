use std::collections::HashSet;

impl Solution {
    pub fn longest_consecutive(nums: Vec<i32>) -> i32 {
        let mut set : HashSet<i32> = nums.into_iter().collect();
        let mut result: i32 = 0;
        for &i in &set {
            if set.contains(&(i-1)) { continue; }
            let mut cpt = 1;
            while set.contains(&(i+cpt)) { cpt+=1; }
            result = result.max(cpt);
        }
        result
    }
}