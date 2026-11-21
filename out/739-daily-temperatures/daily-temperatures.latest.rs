impl Solution {
    pub fn daily_temperatures(temperatures: Vec<i32>) -> Vec<i32> {
        let mut result: Vec<i32> = Vec::with_capacity(temperatures.len());
        let mut stack: Vec<usize> = Vec::with_capacity(temperatures.len());

        for idx in (0..temperatures.len()).rev() {
            while let Some(&top) = stack.last() && temperatures[idx] >= temperatures[top] {
                stack.pop();
            }
            result.push((stack.last().unwrap_or(&idx) - idx) as i32);
            stack.push(idx);
        }
        result.reverse();
        result
    }
}