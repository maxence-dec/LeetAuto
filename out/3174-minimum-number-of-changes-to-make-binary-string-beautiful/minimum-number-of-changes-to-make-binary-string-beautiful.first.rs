impl Solution {
    pub fn min_changes(s: String) -> i32 {
        let mut result = 0;
        let mut c: Vec<char> = s.chars().collect();
        for idx in (0..s.len()).step_by(2) {
            if c[idx] != c[idx+1] { result+=1; }
        }
        result
    }
}