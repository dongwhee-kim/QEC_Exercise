# 4. A Study on Real-time Decoding

**Throughput vs. Latency**
- **Throughput**: The decoder must process syndromes at least as fast as the hardware produces them (one round about every **1 µs**). If it falls behind, the unprocessed syndromes pile up (backlog) and the computation slows down without bound.
- **Latency**: The time from the last syndrome of a decoding window to its correction. Thanks to the Pauli frame, most corrections are never sent to the hardware, so latency matters only when the next operation waits for a correction (e.g., before a T gate).
- A decoder can therefore keep up in throughput (by processing many windows in parallel) and still have a latency much longer than one round. Google's real-time decoder below is an example.

**Decoding Approaches: Offline vs. Real-Time**
- **Offline Decoding**: All syndrome data is recorded during the experiment and decoded after completion (e.g., using high-accuracy neural networks). There is no strict time limit.
- **Real-Time Decoding (Online)**: Errors must be identified and tracked (via Pauli Frame) during the experiment to prevent data backlog and enable adaptive operations.
    - **Status**: Google recently demonstrated real-time decoding capable of sustaining 1 million cycles **[9]**. While they successfully matched the throughput using parallel processing, the **average latency was 63 µs (d=5)** (significantly longer than the 1 µs cycle).
    - **Challenge**: This high latency (avg. 63us) limits the speed of reaction-based logical operations (e.g., non-Clifford gates).
    - **Related Research**: To bridge the gap between cycle time (1 µs) and decoding latency (e.g., avg. 63us at d=5), some research focuses on hardware-accelerated decoders (FPGAs/ASICs) that aim for low decoding latency (<1us) **[10-12]**.

**Exercise**: The decoder you build in [01_Basic 004 Surface Code](../../01_Basic/004_Surface_Code/README.md) is Minimum Weight Perfect Matching (MWPM).

# References
Numbers follow the full list in the [Background index](../README.md#references).

**[9]** "Quantum error correction below the surface code threshold." Nature 638, no. 8052 (2025): 920-926.

**[10]** Das, Poulami, Aditya Locharla, and Cody Jones. "Lilliput: a lightweight low-latency lookup-table decoder for near-term quantum error correction." Proceedings of the 27th ACM International Conference on Architectural Support for Programming Languages and Operating Systems. 2022.

**[11]** Vittal, Suhas, Poulami Das, and Moinuddin Qureshi. "Astrea: Accurate quantum error-decoding via practical minimum-weight perfect-matching." Proceedings of the 50th Annual International Symposium on Computer Architecture. 2023.

**[12]** Alavisamani, Narges, et al. "Promatch: Extending the Reach of Real-Time Quantum Error Correction with Adaptive Predecoding." Proceedings of the 29th ACM International Conference on Architectural Support for Programming Languages and Operating Systems, Volume 3. 2024.

---
Previous: [3. QEC Cycle](../03_QEC_Cycle/README.md) | [Background index](../README.md) | Next: [5. Logical Error Rate](../05_Logical_Error_Rate/README.md)
